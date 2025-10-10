from playwright.sync_api import sync_playwright
import re
import os
import pandas as pd
import numpy as np

dloaded = os.listdir(r"~\test_pdfs")
dloaded_ccodes = [re.sub('_(.+)$','',x) for x in dloaded]

samplesecid = ['F00001F51Q','F00001I2Z5']

urlslist = ("https://global.morningstar.com/en-eu/investments/funds/" + str(i) for i in samplesecid + "/documents?marketID=ie")
downloaded = 0
ccode = ['ah']

for url in urlslist:
    if downloaded == 0 and ccode not in dloaded_ccodes: # loop through secids for each associated prod until a secid works
        print(url)
        with sync_playwright() as p:
            browser = p.chromium.launch(executable_path='[..]chrome.exe')
            page = browser.new_page()
            page.goto(url)

            page.wait_for_timeout(9000)    #page can take a long time to gen if many docs, wait for stable is unstable #ah

            page.screenshot(path="step1.png")

            rejectbuttons = page.get_by_text(text="Reject All").all()

            if(rejectbuttons):
                rejectbuttons[0].click(force=TRUE)
                page.wait_for_timeout(5000)

            page.screenshot(path="step2.png")

            indivs = page.get_by_text(text="Individual").all()

            if(indivs):
                indivs[0].click(force=TRUE)
                page.wait_for_timeout(5000)

            page.screenshot(path="step3.png")

            view_pdf_buttons_locator = page.get_by_text("Download")

            all_buttons = view_pdf_buttons_locator.all()

            # Set up download event handler
            downloads = []

            def download_handler(download):
                downloads.append(download)
                print(f"Download event triggered: {download.suggested_filename}")


            page.on("download", download_handler)

            # Process each button individually to trigger downloads
            for i, button in enumerate(all_buttons):
                try:
                    print(f"\nProcessing PDF button {i + 1}/{len(all_buttons)}")

                    # Clear any previous downloads
                    downloads.clear()

                    # Click the button to trigger download
                    button.click()

                    # Wait a bit for download to start
                    # seems like a long time but trust, can be large
                    page.wait_for_timeout(25000)

                    if downloads:
                        download = downloads[0]
                        suggested_filename = download.suggested_filename
                        print(f"Download started: {suggested_filename}")

                        filename = f"{ccode}_{i+1}_{suggested_filename}"

                        # Ensure filename is safe and has .pdf extension
                        filename = re.sub(r'[^\w\-_.]', '_', filename)
                        if not filename.endswith('.pdf'):
                            filename += '.pdf'

                        # Save the file
                        filepath = os.path.join('test_pdfs',filename)
                        download.save_as(filepath)

                        downloaded = 1

                        print(f"✓ Successfully downloaded: {filename}")
                    else:
                        print(f"✗ No download event triggered for button {i + 1}")

                    # Big delay between downloads to slide under any and all radars
                    page.wait_for_timeout(10000)
                except Exception as e:
                    print(f"✗ Error processing button {i + 1}: {e}")
                    continue
                browser.close()


