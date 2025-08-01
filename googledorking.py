from selenium import webdriver
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as ec
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import TimeoutException
from datetime import datetime
import os


def signatures():
    signature_list = []
    raw = ''
    with open('seo-poison-signatures.txt', 'r') as file:
        file = file.readlines()
    for item in file:
        signature_list.append(item.strip())
    for signature in signature_list:
        if signature != signature_list[-1]:
            raw = f'{raw}"{signature}" OR '
        else:
            raw = f'{raw}"{signature}"'
    raw = f'({raw})'
    return raw


def google_dork(query, chrome, command, wait):
    chrome.get(f'https://www.google.com')
    searchbox = WebDriverWait(chrome, wait).until(
        ec.element_to_be_clickable((By.XPATH, '//div[@jscontroller="vZr2rb"]/textarea[@class="gLFyf"]'))
    )
    searchbox.send_keys(f'{signatures()} AND {command}{query}')
    searchbox.send_keys(Keys.ENTER)


def filter_by_time(chrome, filterbytime, wait):
    tools = WebDriverWait(chrome, wait).until(
        ec.element_to_be_clickable((By.XPATH, '//div[contains(@class, "BaegVc") and @id="hdtb-tls" and contains(text(), "Tools")]'))
    )
    tools.click()
    filter_item_radio = WebDriverWait(chrome, wait).until(
        ec.element_to_be_clickable((By.XPATH, '//div[contains(@class, "AozSsc Yg3U7e")]'))
    )
    filter_item_radio.click()
    if filterbytime == 'Past hour':
        past_hour_button = WebDriverWait(chrome, wait).until(
            ec.element_to_be_clickable((By.XPATH, '//a[@role="menuitemradio" and contains(text(), "Past hour")]'))
        )
        past_hour_button.click()
    elif filterbytime == 'Past 24 hours':
        past_24hours_button = WebDriverWait(chrome, wait).until(
            ec.element_to_be_clickable((By.XPATH, '//a[@role="menuitemradio" and contains(text(), "Past 24 hours")]'))
        )
        past_24hours_button.click()
    elif filterbytime == 'Past week':
        past_week_button = WebDriverWait(chrome, wait).until(
            ec.element_to_be_clickable((By.XPATH, '//a[@role="menuitemradio" and contains(text(), "Past week")]'))
        )
        past_week_button.click()
    elif filterbytime == 'Past month':
        past_month_button = WebDriverWait(chrome, wait).until(
            ec.element_to_be_clickable((By.XPATH, '//a[@role="menuitemradio" and contains(text(), "Past month")]'))
        )
        past_month_button.click()
    elif filterbytime == 'Past year':
        past_year_button = WebDriverWait(chrome, wait).until(
            ec.element_to_be_clickable((By.XPATH, '//a[@role="menuitemradio" and contains(text(), "Past year")]'))
        )
        past_year_button.click()
    else:
        pass


def write_to_file(command, query, url_list, title_list, description_list, currentfile, currentdir, currentpage):
    now = datetime.now()
    date = now.strftime('%d-%m-%Y')
    time = now.strftime('%H-%M-%S')
    localdatetime = now.strftime('%d-%m-%Y, %H:%M:%S')
    dirpath = f'./{date}'
    forbidden = r'\/:*?"<>|'
    newquery = query.translate(str.maketrans('', '', forbidden))
    filepath = f'./{dirpath}/{newquery}--{time}.txt'
    if os.path.exists(currentfile):
        filepath = currentfile
    if os.path.exists(currentdir):
        dirpath = currentdir
    if not os.path.exists(dirpath):
        os.mkdir(dirpath)
    if not os.path.exists(filepath):
        with open(f'{filepath}', 'w'):
            pass
    with open(f'{filepath}', 'a', encoding='utf-8') as file:
        file.write(f'"{command}{query}" executed at: {localdatetime}\n')
        file.write(f'PAGE: {currentpage}\n')
        file.write(f'\n')
        for i in range(min(len(url_list), len(title_list), len(description_list))):
            file.write(f'Link: {url_list[i]}\n')
            file.write(f'Link-title: {title_list[i]}\n')
            file.write(f'Description: {description_list[i]}\n')
            file.write(f'\n')
        file.write(f'-----------------------------------------------------------------------------------------------\n')
        file.write(f'\n')
    return filepath, dirpath


def user_input(query):
    try:
        filter_option = int(input(f'Operations for "{query}":\n1. Filter results by any time (default)\n2. Filter results by past hour\n3. Filter results by past 24 hours\n4. Filter results by past week\n5. Filter results by past month\n6. Filter results by past year\n7. Re-enter search query\n8. Quit program\n'))
        print()
        print()
        if filter_option == 7:
            main()
        elif filter_option == 8:
            print('Program successfully exited.')
            exit()
        elif filter_option < 1 or filter_option > 8:
            print('Invalid input. Defaulting to "Any time".')
            print()
            print()
            filter_option = 1
    except ValueError:
        print('Invalid input. Defaulting to option (Any time)')
        print()
        print()
        filter_option = 1
    try:
        page_amount = int(input('Enter amount of pages to include into the search: '))
        print()
        print()
        if page_amount < 1:
            print(f'Invalid input. Defaulting to 1 page.')
            print()
            print()
            page_amount = 1
    except ValueError:
        print('Invalid input. Defaulting to 1 page.')
        print()
        print()
        page_amount = 1
    return filter_option, page_amount


def search_result_pages(chrome, currentpage, wait):
    if currentpage == 1:
        error_occur = False
        return error_occur
        pass
    else:
        try:
            nextpage = WebDriverWait(chrome, wait).until(
                ec.element_to_be_clickable((By.XPATH, f'//tr[@jsname="TeSSVd"]//a[@aria-label="Page {currentpage}"]'))
            )
            nextpage.click()
            error_occur = False
            return error_occur
        except TimeoutException:
            print(f'search_result_pages():')
            print(f'Next page element not found or currently at the last page. Pages checked: {currentpage - 1}')
            print()
            print()
            error_occur = True
            return error_occur


def check_next_page_existence(chrome, wait, currentpage):
    try:
        WebDriverWait(chrome, wait).until(
            ec.presence_of_element_located((By.XPATH, f'//tr[@jsname="TeSSVd"]//a[@aria-label="Page {currentpage + 1}"]'))
        )
        error_occur = False
        return error_occur
    except TimeoutException:
        print(f'check_next_page_existence():')
        print(f'Program currently at end of page. Pages checked: {currentpage}')
        print()
        print()
        error_occur = True
        return error_occur


def extract_search_results(chrome, filterbytime, wait, currentpage, totalpage):
    try:
        url_list = []
        title_list = []
        description_list = []
        raw_url = WebDriverWait(chrome, wait).until(
            ec.presence_of_all_elements_located((By.XPATH, '//div[@class="yuRUbf"]//a[@jsname="UWckNb"]'))
        )
        titles = WebDriverWait(chrome, wait).until(
            ec.presence_of_all_elements_located((By.XPATH, '//h3[@class="LC20lb MBeuO DKV0Md"]'))
        )
        descriptions = WebDriverWait(chrome, wait).until(
            ec.presence_of_all_elements_located((By.XPATH, '//div[@class="VwiC3b yXK7lf lVm3ye r025kc hJNv6b Hdw6tb"]'))
        )
        for url in raw_url:
            url = url.get_attribute('href')
            url_list.append(url)
        for i in range(min(len(titles), len(descriptions), len(url_list))):
            title_list.append(titles[i].text)
            description_list.append(descriptions[i].text)
        error_occur = False
        return error_occur, url_list, title_list, description_list
    except TimeoutException:
        print(f'extract_search_results():')
        print(f' TimeoutException error had occurred. Cause of error might be due to slow internet speed. Change timeout period or network speed to resolve error.')
        print(f'Filter option: "{filterbytime}"')
        print(f'Search result pages checked: page {currentpage} of {totalpage}.')
        print()
        print()
        error_occur = True
        return error_occur, [], [], []


def captcha_check(chrome, wait):
    try:
        WebDriverWait(chrome, wait).until(
            ec.presence_of_element_located((By.XPATH, '//iframe[@title="reCAPTCHA"]'))
        )
        print(f'Google CAPTCHA detected. Waiting for manual intervention.')
        print()
        print()
    except TimeoutException:
        print('No Google CAPTCHA detected.')
        print()
        print()
        return True
    try:
        WebDriverWait(chrome, 120).until_not(
            ec.presence_of_element_located((By.XPATH, '//iframe[@title="reCAPTCHA"]'))
        )
        print(f'Google CAPTCHA solved. Proceeding with scraping.')
        print()
        print()
        return True
    except TimeoutException:
        print(f'Failed to solve CAPTCHA within 120 seconds.')
        print()
        print()
        return False


def main():
    search_query = input('Enter query: ')
    print()
    print()
    while True:

        filter_option, page_amount = user_input(search_query)

        dork_commands = ['site:']
        wait_time = 10
        filter_option_dict = {1: 'Any time', 2: 'Past hour', 3: 'Past 24 hours', 4: 'Past week', 5: 'Past month', 6: 'Past year'}
        filter_choice = filter_option_dict.get(filter_option, 'Any time')
        current_page = 1
        current_file = current_dir = ''
        over = False

        for command in dork_commands:
            chrome_driver = webdriver.Chrome()
            google_dork(search_query, chrome_driver, command, wait_time)
            if not captcha_check(chrome_driver, wait_time):
                break

            filter_by_time(chrome_driver, filter_choice, wait_time)

            while not over:
                error_occur = search_result_pages(chrome_driver, current_page, wait_time)
                if error_occur:
                    break
                error_occur, url_list, title_list, description_list = extract_search_results(chrome_driver, filter_choice, wait_time, current_page, page_amount)
                if error_occur:
                    break
                current_file, current_dir = write_to_file(command, search_query, url_list, title_list, description_list, current_file, current_dir, current_page)
                if current_page != page_amount:
                    current_page += 1
                else:
                    error_occur = check_next_page_existence(chrome_driver, wait_time, current_page)
                    if error_occur:
                        break
                    print(f'There are more pages than expected. Current page: {current_page}')
                    print()
                    print()
                    while True:
                        verify = input(f'Would you like to continue scraping all the remaining pages? [Y/n] ')
                        print()
                        print()
                        if verify == 'Y' or 'n':
                            break
                    if verify == 'Y':
                        while True:
                            current_page += 1
                            error_occur = search_result_pages(chrome_driver, current_page, wait_time)
                            if error_occur:
                                over = True
                                break
                            error_occur, url_list, title_list, description_list = extract_search_results(chrome_driver, filter_choice, wait_time, current_page, page_amount)
                            if error_occur:
                                over = True
                                break
                            current_file, current_dir = write_to_file(command, search_query, url_list, title_list, description_list, current_file, current_dir, current_page)
                    elif verify == 'n':
                        break
            chrome_driver.quit()


if __name__ == '__main__':
    main()
