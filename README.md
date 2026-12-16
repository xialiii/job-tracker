# Job Tracker

A small web app for keeping track of job applications. I built it while job hunting, because a spreadsheet kept getting messy and I wanted something that felt nicer to use every day.

## Why I made this

I have a PhD in geophysics, and until now the only programs I had written were numerical ones. This is the first piece of software I built from scratch with a real interface. I started with a simple command line version, then turned it into a web app one feature at a time. It is my own job list, so I use it for real, and that kept me honest about what is actually useful.

## What it does

* Add, edit and delete applications (company, position, status, date applied, remarks)
* Status dropdown with colored tags: Applied, Interviewing, Offer, Rejected
* Click a column header to sort. Click again to reverse, once more to clear
* Search by company, position or remarks, and filter by status
* A summary line under the title that doubles as quick filters
* Deleted records go to a Trash for 30 days, and you can undo right after deleting
* Export everything to CSV
* Works with Chinese, Japanese and English text

## Design notes

I tried to make it feel calm, because I look at it every day.

* **Quiet by default.** Only the Add button is strongly colored. Edit and Delete fade into the background until you hover over a row.
* **Undo instead of "Are you sure?"** Confirmation pop-ups interrupt you every time, and after a while you click through them without reading. Deleting is instant, and a small bar lets you undo it. If you notice a mistake later, it is still in the Trash.
* **It remembers where you were.** After editing or deleting, you stay in the same filter, the same sort, and the same scroll position.
* **Small kindnesses.** The new row flashes briefly so you know it worked. The company name is required, with a gentle message instead of a browser pop-up. Dates read "Dec 16", with the year only when it is not this year.

## Technical notes

* Python, Flask, SQLite, plus plain HTML, CSS and a little JavaScript. No front-end framework.
* Pages are rendered on the server with Jinja templates. Editing in place is a bit of JavaScript that swaps text for input boxes.
* All database queries use placeholders instead of string building. Sorting uses a fixed list of allowed column names, so nothing from the URL goes straight into SQL.
* Deleting is a "soft delete": a record gets a `deleted_at` time and is hidden. Trash, undo, search, counts and CSV export all respect that. Records older than 30 days are removed for good.
* The database table is created automatically on first run.
* The CSV file starts with a byte order mark so Excel and Numbers open Japanese and Chinese text correctly.
* It is a single-user app meant to run on your own computer. There is no login, so I would not put it on the public internet as it is.

## Run it locally

1. Clone this repository
2. Install Flask: `pip install -r requirements.txt`
3. Start the app: `python app.py`
4. Open http://127.0.0.1:5001

Your data is stored in a file called `jobs.db` in the project folder. It is not uploaded to GitHub.

## Project layout

    app.py            routes and database code
    main.py           the original command line version
    templates/        index.html, trash.html
    static/style.css  all styling

## What I learned

* How a browser, a server and a database talk to each other
* Handling the boring edge cases: empty input, wrong input, accidental deletes, text in several languages
* Small design choices (spacing, color, wording) change how a tool feels more than I expected

## Ideas for later

* A "next step" field with reminders for follow-ups
* Collapse long remarks and expand on click
* Keyboard shortcuts for editing