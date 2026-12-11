# -*- coding: utf-8 -*-
"""
SEO Ranking Checker - Google Search Rank Query Script
Based on Selenium and webdriver-manager
"""

import time
import random
import re
from urllib.parse import parse_qs, urlencode, urlsplit

import tldextract
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import WebDriverException
from webdriver_manager.chrome import ChromeDriverManager

# ==================== 全局配置项（方便修改） ====================
RESULTS_PER_PAGE = 10  # 每页固定预留的排名名额
PAGE_STAY_MIN = 2  # 页面停留时间最小值（秒）
PAGE_STAY_MAX = 4.5  # 页面停留时间最大值（秒）
# ===============================================================

GOOGLE_URL = "https://www.google.com"
EXTRACT_SUFFIX = tldextract.TLDExtract(
    cache_dir=None, suffix_list_urls=(), include_psl_private_domains=True
)


def create_driver():
    """Create and configure Chrome WebDriver"""
    chrome_options = Options()
    
    chrome_options.add_argument("--incognito")
    
    chrome_options.add_argument(
        "--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/123.0.0.0 Safari/537.36"
    )
    
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option("useAutomationExtension", False)
    
    chrome_options.add_argument("--start-maximized")
    chrome_options.add_argument("--disable-extensions")
    chrome_options.add_argument("--disable-popup-blocking")
    
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
    
    driver.execute_cdp_cmd("Page.addScriptToEvaluateOnNewDocument", {
        "source": """
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined
            })
        """
    })
    
    return driver


def check_captcha_or_block(driver):
    """Check if page has captcha or unusual traffic detection"""
    page_source = driver.page_source
    page_title = driver.title

    # 检查页面标题中的验证码提示（更精确）
    title_indicators = [
        "unusual traffic",
        "detected unusual traffic",
        "sorry",
        "验证",
        "captcha"
    ]

    page_title_lower = page_title.lower()
    for indicator in title_indicators:
        if indicator in page_title_lower:
            print(f"  [DEBUG] 页面标题匹配: '{page_title}'")
            return True

    # 检查页面URL是否被重定向到验证页面
    current_url = driver.current_url.lower()
    if "sorry" in current_url or "captcha" in current_url or "ipv4" in current_url:
        print(f"  [DEBUG] URL重定向到验证页面: '{driver.current_url}'")
        return True

    # 检查是否有明显的验证码iframe或元素
    try:
        # 检查reCAPTCHA iframe
        captcha_iframes = driver.find_elements(By.CSS_SELECTOR, "iframe[src*='recaptcha'], iframe[src*='captcha']")
        if captcha_iframes:
            print(f"  [DEBUG] 检测到验证码iframe")
            return True

        # 检查常见的验证码相关元素
        captcha_elements = driver.find_elements(By.CSS_SELECTOR,
            ".g-recaptcha, #recaptcha, #captcha, [class*='captcha'], [id*='captcha']")
        visible_captcha = [el for el in captcha_elements if el.is_displayed()]
        if visible_captcha:
            print(f"  [DEBUG] 检测到可见的验证码元素")
            return True

        # 检查"unusual traffic"错误页面
        error_divs = driver.find_elements(By.CSS_SELECTOR, "#main, .main-content, #infoDiv")
        for div in error_divs:
            div_text = div.text.lower()
            if "unusual traffic" in div_text or "automated requests" in div_text:
                print(f"  [DEBUG] 检测到异常流量提示")
                return True

    except Exception as e:
        print(f"  [DEBUG] 检查验证码元素时出错: {e}")

    return False


def root_domain(hostname):
    hostname = hostname.lower().rstrip(".")
    try:
        hostname = hostname.encode("idna").decode("ascii")
    except UnicodeError:
        return ""
    parts = EXTRACT_SUFFIX(hostname)
    if parts.domain and parts.suffix:
        return f"{parts.domain}.{parts.suffix}"
    return hostname


def result_hostnames(driver):
    """Read each result's visible breadcrumb and its title URL, in page order."""
    results = driver.execute_script("""
        const root = document.querySelector('#rso') || document.querySelector('#search');
        if (!root) return [];
        const titleSelector = 'h3, [role="heading"][aria-level="3"]';
        const results = new Map();

        for (const node of root.querySelectorAll(`cite, ${titleSelector}`)) {
            if (!node.getClientRects().length || getComputedStyle(node).visibility !== 'visible') continue;
            if (node.closest('#tads, #bottomads')) continue;
            const anchor = node.closest('a[href]');
            const card = node.closest('.yuRUbf, .tF2Cxc, .g, .MjjYud');
            const titles = card?.querySelectorAll(titleSelector);
            const key = titles?.length === 1 ? titles[0] : anchor || node;
            if (!results.has(key)) results.set(key, {citation: '', href: ''});
            const result = results.get(key);
            if (node.matches('cite')) {
                result.citation ||= node.innerText;
                result.href ||= anchor?.href || '';
            } else if (anchor) {
                result.href = anchor.href;
            }
        }
        return [...results.values()];
    """)

    for result in results:
        citation = re.split(r"[\s›»…]", result["citation"].strip(), maxsplit=1)[0]
        href = result["href"]
        if href.startswith(f"{GOOGLE_URL}/url?"):
            params = parse_qs(urlsplit(href).query)
            href = (params.get("url") or params.get("q") or [""])[0]
        for url in (citation, href):
            if not url:
                continue
            if "://" not in url and url == citation:
                if "." not in url:
                    continue
                url = f"https://{url}"
            try:
                destination = urlsplit(url)
            except ValueError:
                continue
            if destination.scheme in ("http", "https") and destination.hostname:
                yield destination.hostname
                break


def search_keyword(driver, keyword, target_domain, max_pages):
    """
    Search for a keyword and find target domain ranking
    
    Args:
        driver: WebDriver instance
        keyword: Search keyword
        target_domain: Target domain to find
        max_pages: Maximum pages to search
    
    Returns:
        Rank of the first matching result (1-indexed), or None if unavailable.
    """
    target_host = root_domain(target_domain)
    if not target_host:
        return None
    search_url = f"{GOOGLE_URL}/search?{urlencode({'q': keyword})}"
    matched_in_source = False
    
    try:
        driver.get(search_url)
        time.sleep(random.uniform(PAGE_STAY_MIN, PAGE_STAY_MAX))
        
        if check_captcha_or_block(driver):
            print("\n" + "=" * 50)
            print("⚠️  检测到验证码或异常流量提示！")
            print("请在浏览器中手动完成验证...")
            print("=" * 50)
            input("完成验证后按回车继续...")
            time.sleep(random.uniform(PAGE_STAY_MIN, PAGE_STAY_MAX))

        for page in range(1, max_pages + 1):
            print(f"  正在检查第 {page} 页...")

            if check_captcha_or_block(driver):
                print("\n" + "=" * 50)
                print("⚠️  检测到验证码或异常流量提示！")
                print("请在浏览器中手动完成验证...")
                print("=" * 50)
                input("完成验证后按回车继续...")
            time.sleep(random.uniform(PAGE_STAY_MIN, PAGE_STAY_MAX))
            
            if target_host in driver.page_source.lower():
                matched_in_source = True
            try:
                for position, hostname in enumerate(result_hostnames(driver), start=1):
                    if position > RESULTS_PER_PAGE:
                        break
                    if root_domain(hostname) == target_host:
                        return (page - 1) * RESULTS_PER_PAGE + position
            except WebDriverException:
                print("  无法读取结果中的网址，使用整页源码匹配。")
            
            if page < max_pages:
                try:
                    next_button = WebDriverWait(driver, 5).until(
                        EC.element_to_be_clickable((By.CSS_SELECTOR, "#pnnext, a[aria-label*='Next'], a[aria-label*='下一页']"))
                    )
                    driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth'});", next_button)
                    time.sleep(random.uniform(PAGE_STAY_MIN, PAGE_STAY_MAX))
                    next_button.click()
                    time.sleep(random.uniform(PAGE_STAY_MIN, PAGE_STAY_MAX))
                except WebDriverException:
                    print(f"  无法找到下一页按钮，可能已到最后一页")
                    break
        
    except Exception as e:
        print(f"  搜索出错: {str(e)}")

    if matched_in_source:
        print("  在整页源码中发现目标域名，但未定位到对应搜索结果。")
    return None


def read_search_groups(file_path):
    """Read URL headers and their keywords in input order."""
    groups = []
    with open(file_path, 'r', encoding='utf-8-sig') as f:
        for line_number, line in enumerate(f, start=1):
            value = line.strip()
            if not value:
                continue
            if value.lower().startswith(("http://", "https://")):
                try:
                    host = urlsplit(value).hostname
                except ValueError:
                    host = None
                if not host or any(character.isspace() for character in value):
                    raise ValueError(f"第 {line_number} 行的网址无效，请填写完整的网址。")
                groups.append((value, host, []))
            elif not groups:
                raise ValueError(f"第 {line_number} 行应为首个网址，请以 http:// 或 https:// 开头。")
            else:
                groups[-1][2].append(value)

    if not groups:
        raise ValueError("第一条非空行应为网址，请以 http:// 或 https:// 开头。")
    return groups


def format_rank(rank):
    return "Null" if rank is None else f"第{rank}名"


def read_max_pages():
    """Prompt until the user enters a positive integer using ASCII digits."""
    while True:
        value = input("请输入最多搜索到第几页（如 5）: ").strip()
        if value.isascii() and value.isdecimal():
            try:
                max_pages = int(value)
            except ValueError:
                pass
            else:
                if max_pages > 0:
                    return max_pages
        print("请输入大于 0 的整数，只使用数字 0–9。")


def main():
    print("=" * 60)
    print("       SEO 排名查询工具 - Google 搜索排名检查")
    print("=" * 60)

    try:
        groups = read_search_groups("input.txt")
    except (OSError, ValueError) as error:
        print(f"错误: 无法读取 input.txt。{error}")
        return 1

    keyword_count = sum(len(keywords) for _, _, keywords in groups)
    if not keyword_count:
        print("错误: 请在 input.txt 的网址下方填写关键词。")
        return 1

    print(f"共读取 {len(groups)} 组网址、{keyword_count} 个关键词\n")
    max_pages = read_max_pages()

    print("正在初始化浏览器...")
    driver = None
    
    try:
        driver = create_driver()
        driver.get(f"{GOOGLE_URL}/ncr")
        print("浏览器初始化成功！\n")
        
        results = []
        found_count = 0
        keyword_index = 0
        with open("output.txt", 'a', encoding='utf-8') as output:
            for url, host, keywords in groups:
                print(f"\n目标网址: {url}")
                if output.tell():
                    output.write("\n")
                output.write(f"{url}\n")
                output.flush()
                group_results = []
                results.append((url, group_results))

                for keyword in keywords:
                    keyword_index += 1
                    print(f"[{keyword_index}/{keyword_count}] 正在搜索: {keyword}")
                    rank = search_keyword(driver, keyword, host, max_pages=max_pages)
                    rank_text = format_rank(rank)
                    print(f"  搜索结果: {rank_text}")
                    result_line = f"{keyword} {rank_text}"
                    output.write(f"{result_line}\n")
                    output.flush()
                    group_results.append(result_line)
                    if rank is not None:
                        found_count += 1

                    if keyword_index < keyword_count:
                        delay = random.uniform(PAGE_STAY_MIN, PAGE_STAY_MAX)
                        print(f"  等待 {delay:.1f} 秒后继续...\n")
                        time.sleep(delay)
        
        print("\n" + "=" * 60)
        print("                    搜索完成！")
        print("=" * 60)
        print(f"\n结果已保存到 output.txt")
        print(f"\n排名汇总:")
        print("-" * 40)
        
        for url, group_results in results:
            print(url)
            for result_line in group_results:
                print(result_line)
            print()
        
        print("-" * 40)
        print(f"共找到 {found_count} 个关键词有排名")
        
    except Exception as e:
        print(f"\n程序出错: {str(e)}")
        
    finally:
        if driver:
            print("\n正在关闭浏览器...")
            driver.quit()
        
        input("\n按回车键退出...")


if __name__ == "__main__":
    raise SystemExit(main())
