from playwright.sync_api import sync_playwright
import re
import requests
import os

##handler examples
#Usage
#An example that closes a "Sign up to the newsletter" dialog when it appears:
#```py # Setup the handler. async def handler():

#await page.get_by_role("button", name="No thanks").click()
#await page.add_locator_handler(page.get_by_text("Sign up to the newsletter"), handler)
# Write the test as usual. await page.goto("https://example.com ") await page.get_by_role("button", name="Start here").click() ```
#An example that skips the "Confirm your security details" page when it is shown:
#```py # Setup the handler. async def handler():

#await page.get_by_role("button", name="Remind me later").click()
#await page.add_locator_handler(page.get_by_text("Confirm your security details"), handler)
# Write the test as usual. await page.goto("https://example.com ") await page.get_by_role("button", name="Start here").click() ```

# reject button
# < button
# id = "onetrust-reject-all-handler" > Reject
# All < / button >

# await page.addLocatorHandler(page.getByRole('button', {name: 'Accept all cookies'}), async () = > {
#    await page.getByRole('button', {name: 'Reject all cookies'}).click();
# });
# await page.goto('https://example.com');
# await page.getByRole('button', {name: 'Start here'}).click();

# page.add_locator_handler(page.get_by_text(text="Reject All"))
# page.get_by_text(text="Reject All").click()

#table of urls with ccodes

#bruh this looped like 'C' then '1'...
#ccodes = ('C1')
ccodes = ['C1']

for ccode in ccodes:

    urlslist = ('https://global.morningstar.com/en-gb/investments/funds/F000000000/documents','https://global.morningstar.com/en-gb/investments/funds/F00000Y9WH/documents','https://global.morningstar.com/en-gb/investments/funds/F000000000/documents')
    downloaded = 0

    for url in urlslist:
        if downloaded == 0: # loop through secids for each ccode until a download works
            print(url)
            with sync_playwright() as p:
                browser = p.chromium.launch(executable_path='C:\\Users\\brend\\AppData\\Local\\ms-playwright\\chromium-1179\\chrome-win\\chrome.exe')
                page = browser.new_page()
                #Every language
                #page.goto("https://global.morningstar.com/en-eu/investments/funds/F00000Y9WH/documents")
                #English
                #page.goto("https://global.morningstar.com/en-gb/investments/funds/F00000Y9WH/documents")
                #Break test
                page.goto(url)

                page.wait_for_timeout(5000)

                page.screenshot(path="step1.png")

                rejectbuttons = page.get_by_text(text="Reject All").all()
                rejectbuttons[0].click()

                #doesnt change the language uncertainty so meh
                #acceptbuttons = page.get_by_text(text="Accept All Cookies").all()
                #acceptbuttons[0].click()

                page.wait_for_timeout(5000)

                page.screenshot(path="step2.png")

                page.get_by_text(text="Individual").click()

                page.wait_for_timeout(5000)

                page.screenshot(path="step3.png")

                view_pdf_buttons_locator = page.get_by_text("Download")

                all_buttons = view_pdf_buttons_locator.all()

                #print(all_buttons)

                #not needed now that engb exists to filter english language docs
               # table = page.get_by_role('table')
               # allRows = table.locator('tr').all()

                #tableData = []
                #print(allRows)

                #for i,row in enumerate(allRows):
                #    cells = row.locator('th, td').all()
                #    print(cells)
                    #java
                    #rowData = Promise.all(cells.map(cell => cell.textContent()))
                    #tableData.push(rowData);
                #console.log(tableData);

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

                        # Wait for button to be visible and clickable
                        #expect(button).to_be_visible()

                        # Clear any previous downloads
                        downloads.clear()

                        # Click the button to trigger download
                        button.click()

                        # Wait a bit for download to start
                        page.wait_for_timeout(10000)

                        if downloads:
                            download = downloads[0]
                            suggested_filename = download.suggested_filename
                            print(f"Download started: {suggested_filename}")

                            filename = f"{ccode}_{i+1}_{suggested_filename}"

                            #for this purpose, generates the title "download", worse!
                            # Generate a better filename from the button context if possible
                            #try:
                            #    # Try to get more context about what this PDF represents
                            #    # Look for nearby text or elements that might indicate the product
                            #    button_context = button.locator("xpath=..").text_content()
                            #    if button_context:
                            #        # Extract meaningful parts from context
                            #        context_parts = button_context.strip().split()
                            #        if context_parts:
                            #            context_name = "_".join(context_parts[:3])  # Take first 3 words
                            #            filename = f"{context_name}_{i + 1}.pdf"
                            #        else:
                            #            filename = suggested_filename
                            #    else:
                            #        filename = suggested_filename
                            #except:
                            #    filename = suggested_filename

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
                #view_pdf_buttons_locator = page.get_by_alt_text("Download")
                #alt_buttons = view_pdf_buttons_locator.all()
                #print(alt_buttons)

                browser.close()