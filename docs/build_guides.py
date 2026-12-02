"""Generate the two BusinessIQ handbooks using the installed ReportLab package."""
from pathlib import Path
from xml.sax.saxutils import escape
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Preformatted, KeepTogether
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4

OUT=Path(__file__).resolve().parent
INK=colors.HexColor('#152d26'); GREEN=colors.HexColor('#28765a'); MINT=colors.HexColor('#eaf5ef'); GREY=colors.HexColor('#56645e')
styles=getSampleStyleSheet()
styles.add(ParagraphStyle(name='TitleB',fontName='Helvetica-Bold',fontSize=29,leading=34,textColor=INK,spaceAfter=18))
styles.add(ParagraphStyle(name='SubB',fontName='Helvetica-Bold',fontSize=14,leading=19,textColor=GREEN,spaceBefore=14,spaceAfter=7,keepWithNext=True))
styles.add(ParagraphStyle(name='BodyB',fontName='Helvetica',fontSize=11,leading=16,textColor=INK,spaceAfter=9))
styles.add(ParagraphStyle(name='SmallB',fontName='Helvetica',fontSize=9,leading=13,textColor=GREY,spaceAfter=7))
styles.add(ParagraphStyle(name='CodeB',fontName='Courier',fontSize=9,leading=14,textColor=INK,spaceAfter=0))
styles.add(ParagraphStyle(name='CellB',fontName='Helvetica',fontSize=10,leading=14,textColor=INK))

def p(text,style='BodyB'): return Paragraph(text,styles[style])
def title(text): return p(text,'TitleB')
def h(text): return p(text,'SubB')
def bullet(text): return p('• '+text)
def code(text):
    box=Table([[Preformatted(text,styles['CodeB'])]],colWidths=[483])
    box.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),MINT),('BOX',(0,0),(-1,-1),.5,colors.HexColor('#cee0d6')),('LEFTPADDING',(0,0),(-1,-1),12),('RIGHTPADDING',(0,0),(-1,-1),12),('TOPPADDING',(0,0),(-1,-1),10),('BOTTOMPADDING',(0,0),(-1,-1),10)]))
    return KeepTogether([box,Spacer(1,12)])
def table(rows,widths=(150,333)):
    data=[[p(escape(str(cell)),'CellB') for cell in row] for row in rows]
    t=Table(data,colWidths=widths,repeatRows=1,hAlign='LEFT')
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),MINT),('VALIGN',(0,0),(-1,-1),'TOP'),('LINEBELOW',(0,0),(-1,-1),.4,colors.HexColor('#dce5df')),('LEFTPADDING',(0,0),(-1,-1),9),('RIGHTPADDING',(0,0),(-1,-1),9),('TOPPADDING',(0,0),(-1,-1),8),('BOTTOMPADDING',(0,0),(-1,-1),8)]))
    return t
def link(label,url): return p(f'<link href="{url}" color="#28765a"><u>{label}</u></link>','SmallB')
def page(name,*content): return [title(name),*content]

def write(name,label,pages):
    def footer(c,doc):
        c.setStrokeColor(colors.HexColor('#cddcd3'));c.line(56,51,A4[0]-56,51)
        c.setFillColor(GREY);c.setFont('Helvetica',8)
        c.drawString(56,35,'BUSINESSIQ  /  '+label)
        c.drawRightString(A4[0]-56,35,f'{doc.page} / {len(pages)}')
        c.setFont('Helvetica-Bold',8);c.setFillColor(GREEN)
        c.drawString(56,A4[1]-33,'BUSINESSIQ     SIMPLE ENGLISH GUIDE')
    content=[]
    for i,items in enumerate(pages):
        if i: content.append(PageBreak())
        content.extend(items)
    doc=SimpleDocTemplate(str(OUT/name),pagesize=A4,rightMargin=56,leftMargin=56,topMargin=64,bottomMargin=66,title=label,author='BusinessIQ',subject='Project-specific instructions in simple English')
    doc.build(content,onFirstPage=footer,onLaterPages=footer)
    print(OUT/name)

deploy=[
page('Put BusinessIQ online',
 p('A complete guide to Vercel, Render and the requirements already prepared.'),
 h('What this guide helps you do'),
 p('Publish the website on Vercel, run its Python backend on Render, and save online data in PostgreSQL. A visitor opens one website address and uses the connected application.'),
 h('Current project status'),
 p('The project is in E:\\BusinessIQ. Frontend and backend packages were installed. Both local servers responded successfully during setup. The latest frontend production build passed after the design and animation updates.'),
 p('<b>The Render backend health endpoint has been verified at https://businessiq-ts8j.onrender.com.</b> The Vercel frontend has not been deployed yet. Browser visual review, hosted PostgreSQL persistence and optional external AI calls remain unverified.'),
 h('Read in this order'),
 table([['Page','What you will learn'],['2','How the application works and what was completed'],['3','Software and package requirements'],['4','Prepare the project and put it on GitHub'],['5','Create the Render database and backend'],['6','Deploy the Vercel frontend and connect both services'],['7','Check the live site, update it and solve problems'],['8','Settings reference and official help links']],(45,438)),
 Spacer(1,16),p('Prepared 2 December 2026. Dashboard labels and hosting plans can change.','SmallB')),
page('1. Understand the application',
 p('BusinessIQ helps a retail business understand sales, products, customers and inventory. It also offers forecasts, simple what-if scenarios and downloadable reports.'),
 table([['Part','Plain English explanation'],['Frontend on Vercel','The pages, buttons, charts and 3D illustrations that visitors see. Built with React and Vite.'],['Backend on Render','The Python service that checks sign-in, reads records and calculates results. Built with FastAPI.'],['PostgreSQL on Render','The online database that stores users, workspaces, sales and other records.'],['Browser connection','The frontend sends API requests to the backend. The backend reads the database and sends back results.']]),
 h('Work completed in this project'),
 bullet('Installed JavaScript packages and Python requirements. Created a Python virtual environment and a frontend package lock file.'),
 bullet('Added Vercel routing that forwards /api requests to the Render backend. Other hosts can use VITE_API_BASE_URL for direct access.'),
 bullet('Added CORS_ORIGINS so the backend can accept browser requests from your website address. Added support for normal Render PostgreSQL connection URLs.'),
 bullet('Added render.yaml with backend build, start and health-check settings.'),
 bullet('Redesigned the landing page with clearer explanations, feature tabs, a workflow and FAQs. Added meaningful projected 3D scenes for sales, stock and forecasting.'),
 bullet('Added scroll reveals, chart drawing, dashboard entrances and interface transitions. A saved motion setting and device reduced-motion preferences control movement.'),
 p('The 3D scenes are illustrations. Dashboard charts and totals use stored records. The default assistant uses analytics rules; an external AI provider is optional.','SmallB')),
page('2. Requirements you need',
 p('For online deployment, use a GitHub account, a Vercel account and a Render account. Your repository must contain frontend, backend and the project files. Review the selected hosting and database plan before creating a service.'),
 h('Software and versions'),
 table([['Requirement','Project setting'],['JavaScript runtime','Node.js. Node 24.13.0 was available locally; the README recommends Node 22 for setup.'],['Frontend packages','React 18.3.1, React DOM 18.3.1 and Vite 6.4.1. package-lock.json records the installed dependency tree.'],['Python','The existing local virtual environment uses Python 3.14. The Render blueprint currently specifies Python 3.12.8.'],['Package files','frontend/package.json and backend/requirements.txt are the sources for installation.']]),
 h('Python packages and why they are included'),
 table([['Package','Purpose'],['fastapi, uvicorn','Provide and run the API server.'],['sqlalchemy, psycopg[binary]','Read and write database records; connect to PostgreSQL.'],['pandas, numpy, scikit-learn','Prepare data, calculate metrics and train models.'],['openpyxl, python-multipart','Read Excel files and accept uploaded files.'],['argon2-cffi','Hash account passwords.'],['reportlab, httpx','Create PDF reports and make HTTP requests.'],['pytest','Run the existing automated API tests when required.']]),
 p('The backend requirements file uses version ranges. A future installation may select newer compatible versions. Docker and an AI API key are optional; neither is needed for this deployment route.','SmallB')),
page('3. Prepare and upload the code',
 h('Step 1: build the frontend'),
 p('Open PowerShell and run these commands. A successful build creates frontend/dist.'),
 code('cd E:\\BusinessIQ\\frontend\nnpm.cmd run build'),
 h('Step 2: create a GitHub repository'),
 p('Create an empty GitHub repository, for example businessiq. Use Git or GitHub Desktop to add E:\\BusinessIQ and publish it. If this folder already has a repository, use that repository instead of initializing another one.'),
 p('For a new repository, these are the Git commands. Install Git first if the git command is not available. Replace YOUR-USERNAME with your GitHub username.'),
 code('cd E:\\BusinessIQ\ngit init\ngit add .\ngit commit -m "Prepare BusinessIQ for deployment"\ngit branch -M main\ngit remote add origin https://github.com/YOUR-USERNAME/businessiq.git\ngit push -u origin main'),
 h('Step 3: check what was uploaded'),
 p('Include frontend/src, frontend/public, package.json, package-lock.json, backend/app.py, backend/requirements.txt and render.yaml. Keep the README and sample datasets so the project is easy to understand.'),
 p('Do not upload node_modules, .venv, dist, local database files, passwords or real API keys. The existing .gitignore covers the main generated folders, .env and local database files. Check any extra secret files you created yourself.'),
 h('Build, deploy and runtime mean different things'),
 p('<b>Build:</b> prepare the frontend files for visitors. <b>Deploy:</b> publish the service. <b>Runtime:</b> the environment where the server keeps running. Vercel serves the built frontend. Render runs the API process.')),
page('4. Set up the Render backend',
 h('Step 1: create PostgreSQL'),
 p('In Render, choose New, then Postgres. Give the database a name such as businessiq-db. Select a region and a suitable plan. When it is ready, copy its Internal Database URL. The API must use the same region to connect through the private network.'),
 link('Official help: create and connect to Render Postgres','https://render.com/docs/postgresql-creating-connecting'),
 h('Step 2: create a Web Service'),
 p('Connect Render to your GitHub repository. Choose the Python runtime, then enter these project-specific settings:'),
 table([['Setting','Value'],['Root Directory','backend'],['Build Command','pip install -r requirements.txt'],['Start Command','uvicorn app:app --host 0.0.0.0 --port $PORT'],['Health Check Path','/api/health'],['PYTHON_VERSION','3.12.8 (matches the included blueprint)'],['DATABASE_URL','Your database Internal Database URL']]),
 h('Step 3: deploy and check the API'),
 p('Deploy the service and wait for the logs to show successful startup. Open the actual Render address followed by /api/health. The response should be {"status":"ok"}. Copy the base address, such as https://your-api.onrender.com, for the next page.'),
 p('Your existing Render service uses the backend Dockerfile. Its start command now uses the PORT assigned by Render. Keep this existing service; the native Python settings above are an alternative setup. The Vercel proxy does not need CORS_ORIGINS.'),
 p('The app creates its tables on startup. A new online database starts empty; the local SQLite data is not copied automatically. Do not use a temporary server file for long-term hosted records.','SmallB'),
 link('Official help: deploying FastAPI on Render','https://render.com/docs/deploy-fastapi')),
page('5. Deploy the Vercel frontend',
 h('Step 1: import the GitHub repository'),
 p('In Vercel, create a project from Sathwik12345678/businessiq. Use the updated main branch and set the root directory to frontend.'),
 table([['Setting','Value'],['Framework Preset','Vite'],['Root Directory','frontend'],['Install Command','npm ci, or the detected npm default'],['Build Command','npm run build'],['Output Directory','dist'],['API environment variable','Not required for Vercel']]),
 h('Step 2: deploy'),
 p('Click Deploy. The frontend/vercel.json file forwards /api requests to https://businessiq-ts8j.onrender.com/api. Vercel builds use this route even if an old VITE_API_BASE_URL variable is present. This supports production and preview addresses.'),
 p('The top-level vercel.json also supports the repository root. Prefer the frontend root setup above.'),
 h('Step 3: check the connection'),
 p('Open your Vercel address followed by /api/health. It should show status ok. Then open the site, launch the demo and download a report. You can share the Vercel address once these checks pass.'),
 h('How the connection works'),
 p('The browser requests /api on its own website address. Vercel forwards that request to Render. This avoids a direct cross-origin browser request, so the backend does not need a list of your Vercel preview addresses.'),
 p('If the Render address changes, update the destination in both vercel.json files and redeploy. Local development still connects to port 8000. Non-Vercel hosts can use VITE_API_BASE_URL with CORS_ORIGINS on the backend.'),
 link('Official help: Vercel rewrites','https://vercel.com/docs/rewrites')),
page('6. Check and troubleshoot',
 h('Check the live application'),
 bullet('Check the Render /api/health address. Then open Vercel and choose Explore the live demo. Change an Overview filter and open Forecasting.'),
 bullet('Download a report. Create a workspace, import a sample file and check that its records remain after signing out and signing in again.'),
 bullet('Try a phone, keyboard navigation and the motion toggle. These checks still need to be performed on the hosted site.'),
 h('Common problems'),
 table([['What you see','What to check'],['The landing page works, but the demo fails','Check the backend health URL and the Vercel /api/health URL. Confirm that the latest vercel.json is deployed.'],['CORS error in the browser','Redeploy the latest Vercel code to use its /api proxy. Direct access on other hosts needs matching CORS_ORIGINS.'],['Backend fails during startup','Read Render logs. Check the database URL, region, Python version and app:app start command.'],['Vercel build fails','Confirm frontend is the root and dist is the output folder. Read the first useful build error.'],['Old API address is still used','Update the destination in both vercel.json files and redeploy. Other hosts use their API environment variable.'],['Service feels slow or stops','Read service logs and current plan limits. Some plans may sleep or have usage limits.']]),
 h('Publish later changes'),
 p('Edit the local project, build it, commit the change and push to the connected branch. Check the auto-deploy settings in both services, or trigger their deployments manually. Confirm the health URL and a demo session again. Keep a database backup before changes to stored data.')),
page('7. Keep these settings handy',
 table([['Variable','Where it belongs / what it does'],['VITE_API_BASE_URL','Other frontend hosts: the public API origin. Vercel uses its configured /api proxy instead.'],['DATABASE_URL','Render backend: the private PostgreSQL connection URL. Keep it secret.'],['CORS_ORIGINS','Optional backend setting for direct browser requests. Vercel proxy requests do not need it.'],['PYTHON_VERSION','Render backend: 3.12.8 in the included blueprint.'],['OPENAI_API_KEY','Optional Render backend setting for an external AI provider. Keep it secret.'],['OPENAI_MODEL','Optional Render backend setting for the model available to your API account.']]),
 h('What render.yaml does'),
 p('The file describes one Python Web Service rooted in backend. Its health check is /api/health. A Render Blueprint can read it instead of you entering the service fields manually. It prompts for DATABASE_URL. CORS_ORIGINS defaults to empty. It does not create a PostgreSQL database for you; create that separately first.'),
 h('Optional AI and current limits'),
 p('The app works without an AI key. If you enable the external provider, set both AI variables on the backend and restart it. Provider calls may have separate charges. The current app is an MVP. Email verification, password recovery and database migrations are not yet implemented.'),
 h('Official references'),
 link('Render: FastAPI deployment','https://render.com/docs/deploy-fastapi'),
 link('Render: PostgreSQL connections','https://render.com/docs/postgresql-creating-connecting'),
 link('Render: Blueprint settings','https://render.com/docs/blueprint-spec'),
 link('Vercel: Vite projects','https://vercel.com/docs/frameworks/frontend/vite'),
 link('Vercel: environment variables','https://vercel.com/docs/environment-variables'),
 p('This guide also uses the actual project files: README.md, render.yaml, frontend/package.json, backend/requirements.txt and the current application code.','SmallB'))
]

local=[
page('Run and explore BusinessIQ',
 p('A simple guide to starting the app on your Windows computer and using every main section.'),
 h('Start here'),
 p('Your project folder is E:\\BusinessIQ. The required packages have already been installed in this folder. You normally need only two terminal commands to start the two servers. Those commands are on the next page.'),
 p('The frontend shows the website. The backend reads your records and calculates the results. Keep both running while you use the app. The local database is created automatically, and you do not need an AI key for the demo.'),
 h('Guide map'),
 table([['Page','What you will do'],['2','Start, stop and restart the application'],['3','Install again on another computer or fix startup'],['4','Explore the landing page and enter a workspace'],['5','Read Overview, Sales and Products pages'],['6','Import data and add transactions'],['7','Use Customers and Inventory'],['8','Use Forecasting and Decision center'],['9','Use the assistant, What-if lab and Reports'],['10','Manage a team, finish a demo and understand the data']],(45,438)),
 Spacer(1,16),p('Prepared 2 December 2026. Button names follow the current project. Values depend on your data and selected filters.','SmallB')),
page('1. Start the app in two terminals',
 h('Terminal 1: start the backend'),
 p('Open PowerShell or a VS Code terminal. Paste these commands:'),
 code('cd E:\\BusinessIQ\\backend\n.\\.venv\\Scripts\\python.exe -m uvicorn app:app --reload --port 8000'),
 p('Wait for the message saying the application has started. Leave this terminal open. The first start can take longer because Python loads the data and model packages.'),
 h('Terminal 2: start the frontend'),
 p('Open a second terminal. Paste these commands:'),
 code('cd E:\\BusinessIQ\\frontend\nnpm.cmd run dev'),
 h('Open the site'),
 p('<link href="http://127.0.0.1:5173" color="#28765a"><u>http://127.0.0.1:5173</u></link> is the website. The frontend forwards local /api requests to port 8000. No Vercel or Render account is needed for local use.'),
 p('Check the backend at <link href="http://127.0.0.1:8000/api/health" color="#28765a"><u>http://127.0.0.1:8000/api/health</u></link>. You should see {"status":"ok"}. API documentation is available at http://127.0.0.1:8000/docs.'),
 h('Stop and restart'),
 p('Press Ctrl+C in each terminal to stop its server. Closing the browser alone does not stop the servers. To restart later, run the same commands. You do not need to reinstall packages each time.'),
 p('Local records are stored in backend/businessiq.db unless you set DATABASE_URL. Keep that file to keep your data. The two servers were stopped at the end of the earlier setup work.','SmallB')),
page('2. First-time setup and fixes',
 p('Skip installation if the existing project still starts. The local setup used Node 24.13.0 and Python 3.14. The README also provides a Python 3.12 setup route.'),
 h('If you move the project to another computer'),
 p('Install Node.js, Python and a code editor. Recreate the virtual environment on the new computer instead of copying .venv. In backend, use an installed Python version. For example, with Python 3.12:'),
 code('cd E:\\BusinessIQ\\backend\npy -3.12 -m venv .venv\n.\\.venv\\Scripts\\python.exe -m pip install -r requirements.txt'),
 p('Then install the frontend packages:'),
 code('cd E:\\BusinessIQ\\frontend\nnpm.cmd ci'),
 p('If you installed Python 3.14 instead, use py -3.14 in the environment creation command. The existing project environment already uses that version.'),
 h('Common startup problems'),
 table([['Problem','Simple fix'],['npm.ps1 is blocked','Use npm.cmd, as shown in this guide.'],['npm is not recognized','Install Node.js, then reopen the terminal.'],['Python cannot be found','Run py --list and use an installed version. A listed version can still point to a missing installation.'],['Port already in use','Stop the older copy of this app before starting another.'],['Cannot connect to backend','Check the backend terminal and /api/health. Keep both servers running.'],['No data appears','Launch the demo or import records into a registered workspace.']]),
 p('The backend does not automatically read .env.example. That file only shows possible settings. Set backend variables in the terminal or hosting dashboard when you need them.','SmallB')),
page('3. Enter the website',
 h('Explore the landing page'),
 p('The first page explains what BusinessIQ does. The hero shows an illustrative 3D sales scene. Scroll down to read the platform explanation, workflow, principles and common questions.'),
 bullet('Select Sales &amp; margins, Inventory or Forecasting to change the feature explanation and its 3D scene.'),
 bullet('Use the navigation links to jump to Platform, How it works or Questions.'),
 bullet('Open FAQ questions to read their answers. Choose Back to top at the bottom when you finish.'),
 h('Choose how to begin'),
 table([['Choice','What happens'],['Explore the live demo','Creates an isolated workspace with 420 days of generated retail records. No upload is needed.'],['Get started','Opens account registration. Enter your name, business name, email and a password with at least eight characters.'],['Sign in','Opens the login form for an existing account.']]),
 p('A new registered workspace starts empty. The demo is the easiest first walkthrough. If the browser restores an existing workspace immediately, sign out to return to the landing page.'),
 h('Control the appearance'),
 p('The landing page has a Pause motion button. The workspace has an animation control near the theme button. Your choice is saved in this browser. Device reduced-motion settings take priority. Some 3D models inside workspace headings are intentionally still.'),
 p('Use the theme button in the workspace to switch between light and dark. On small screens, use the menu button to open navigation. Buttons and tabs can also be reached with the keyboard.'),
 p('The 3D illustrations are concept models, not live measurements. The demo also uses synthetic data, clearly marked in the workspace.','SmallB')),
page('4. Understand business performance',
 h('Overview'),
 p('Start with the summary numbers. Revenue describes sales value; gross profit subtracts product cost. Orders count orders, and average order value describes revenue per order. Hover over a chart to inspect its labels.'),
 p('Try a date range, branch and category. For example, choose Hyderabad in the demo. Watch the totals and charts change. Reset the filters to return to the wider view. Empty filtered results mean no matching records were found.'),
 h('Sales &amp; financials'),
 p('Open this section to compare revenue and gross profit over time. Look for periods where sales rise but profit does not rise at the same rate. Check the underlying product costs before drawing a conclusion.'),
 p('These figures do not include operating expenses such as rent and salaries. Gross profit is different from the final net profit of a business.'),
 h('Products &amp; branches'),
 p('Review product and branch rankings to understand where sales are coming from. Change the filters to compare a category or location. A top-selling product is not always the product with the best margin.'),
 h('A useful first exercise'),
 bullet('Open Overview and note the revenue for all branches.'),
 bullet('Choose one branch and compare its revenue and profit.'),
 bullet('Open Products &amp; branches and look at its leading products.'),
 bullet('Return to the full view before continuing the walkthrough.'),
 h('How the filters behave'),
 p('Overview, Sales and Products share the dashboard filters. Forecasting uses the selected branch and category, but uses the full available history instead of the dashboard date range. Other tools explain their own scope; do not assume every page uses the same date filter.'),
 p('Motion effects introduce cards and draw charts. They change presentation, not the stored values or calculations.','SmallB')),
page('5. Import and manage records',
 h('Upload a file'),
 p('Open Data management. Choose Sample CSV to download a template, or browse to datasets/sample_sales.csv. Use datasets/forecast_sample.csv for a longer, 180-day example. CSV and XLSX files are supported, up to 12 MB and 100,000 rows.'),
 bullet('Choose a sales file, then click Upload and map.'),
 bullet('Match each app field to the right file column. Required fields have an asterisk. Review the preview rows.'),
 bullet('Click Validate rows. Read the valid, duplicate and invalid counts.'),
 bullet('Correct invalid source rows or mappings and validate again. Confirm import is unavailable while invalid rows remain.'),
 bullet('Click Confirm import. Read the receipt and check Import history and Transactions. Duplicate records are skipped.'),
 h('Fields to include'),
 table([['Required','Optional'],['date, order_id, product, quantity, unit_price','category, branch, customer_id, unit_cost, returned']],(240,243)),
 p('Use dates such as 2026-01-01, positive whole-number quantities, and nonnegative prices with up to two decimal places. Money is displayed in INR. Use a complete unit_cost column for meaningful gross profit.'),
 h('Add one transaction'),
 p('Choose Add transaction. Fill the required fields, add cost and other details where available, then click Save transaction. Use the Returned checkbox only for a returned order line.'),
 h('Find and review records'),
 p('Use Search product or order, then Previous and Next to move through transaction pages. If profit seems too high, check whether costs were omitted. Missing cost is treated as zero.'),
 p('For repeat imports, the same workspace, order ID and product identify a duplicate. Merge repeated product lines within an order before importing.','SmallB')),
page('6. Customers and inventory',
 h('Customers'),
 p('Open Customers to see customer groups and a customer performance table. The table shows customer ID, segment, days since purchase, order count and revenue. Customers are ranked by net sales, with up to 100 listed.'),
 p('Segments use simple purchasing rules. They help organize the data; they do not explain why a customer bought or stopped buying. Missing customer IDs are not counted as known customers.'),
 h('Customer churn analysis'),
 p('The churn section uses a trained classification model and reports performance on held-out historical data. Run its analysis when enough history is available. The demo is a better example than the short sample file.'),
 p('The model needs at least 270 days of history and examples from both outcome groups. If the app reports insufficient data, add suitable history rather than treating the missing result as an error. A risk estimate is not a certain future outcome.'),
 h('Inventory'),
 p('Open Inventory. In Stock planning, enter a product name, branch, on-hand units and supplier lead time in days. Use the same product and branch names as your sales records. Click Save stock.'),
 p('Read the Inventory watchlist. It shows current stock, lead days, estimated demand and shortfall. The estimate uses average daily sales from the last 30 days multiplied by lead time.'),
 h('Simple example'),
 p('Suppose recent sales average 2 units per day and the supplier takes 7 days. Estimated lead-time demand is 14 units. With 10 units in stock, the estimated shortfall is 4 units.'),
 p('This planning method does not include incoming deliveries or safety stock. Review the result alongside what you know about your supplier and upcoming events.','SmallB')),
page('7. Forecasts and decisions',
 h('Forecasting'),
 p('Open Forecasting. Choose a horizon of 7, 30 or 90 days, then click Run forecast. The app may load its default 30-day forecast when you first open the page.'),
 bullet('Read Forecast total for the selected future period.'),
 bullet('Look at Historical revenue and Forecast on the chart.'),
 bullet('Review the Selected model and Daily holdout MAE.'),
 bullet('Read Model evaluation and Recent model runs.'),
 p('The backend compares a weekly seasonal baseline with Ridge autoregression, a model that learns from earlier sales. It tests them on later historical days that were held back from training, then chooses using MAE.'),
 table([['Term','Simple meaning'],['MAE','Average size of the prediction error. Lower is better on the same evaluation.'],['RMSE','Another error measure that gives larger mistakes more weight.'],['WAPE','Total absolute error compared with the actual sales total, expressed as a percentage.'],['Shaded band','A range based on past errors. It is not a guaranteed range for future sales.']]),
 p('Forecasting needs at least 56 calendar days and 28 active sales dates. It uses full history for the selected branch and category. A narrow selection can leave too little data even when the full workspace has enough.'),
 h('Decision center'),
 p('Open Decision center to review signals about revenue changes, product concentration, gross margin or unusual values. Read both the evidence and the suggested action. Signals appear only when the data triggers them.'),
 p('A signal identifies something worth investigating. It does not prove the cause. Use it to choose the next question, then check the relevant transactions or business context.')),
page('8. Ask, experiment and report',
 h('AI assistant'),
 p('Open AI assistant. Ask a short question such as "Which products lead revenue?", "Compare branches", or "Show the sales forecast". Read the answer and its supporting evidence.'),
 p('The default mode uses deterministic analytics tools. It works without an external AI key after installation. If the backend is configured with an external provider, it can add generated wording. Provider errors can fall back to the local answer.'),
 h('What-if lab'),
 p('Open What-if lab. Adjust Selling price, Sales volume and Unit cost. Each slider supports changes from -50% to +50%. Click Calculate scenario to compare the baseline and the hypothetical result.'),
 p('Try price +10%, volume 0% and cost 0%. The scenario increases revenue under the assumption that volume stays the same. It does not predict whether customers will buy fewer units after a price increase.'),
 p('The baseline uses the latest 30 days. Revenue, cost, profit and margin are compared. Changes to scenario controls do not rewrite your sales records.'),
 h('Reports'),
 p('Open Reports. Choose the available report filters. Download the format you need:'),
 table([['Format','When it is useful'],['PDF','A readable performance summary for viewing or sharing.'],['Excel / XLSX','A workbook with KPI and monthly trend worksheets.'],['CSV','Portable monthly revenue and gross profit data for another tool.']]),
 p('Open the downloaded file and confirm it matches the filters you intended. Report exports summarize the data; they are not a complete backup of every workspace table.'),
 h('Keep the distinction clear'),
 p('An assistant answer explains evidence. A forecast estimates future values. A what-if scenario applies your assumptions. A report summarizes existing results. Each supports a different question.')),
page('9. Team settings and a full demo',
 h('Workspace settings'),
 p('Review the workspace name, account, role, currency and data type. Read the activity log to see recorded actions. Its displayed timestamps use UTC.'),
 p('In a registered workspace, an owner can choose analyst or viewer and create a single-use invite code. Codes expire after 48 hours. The teammate registers or signs in, opens settings, enters the code and chooses Join. Use the available Switch to buttons to move between workspaces.'),
 p('Owners and analysts can write business records. Viewers can read results but cannot write transactions. The demo does not provide the registered-workspace invitation flow.'),
 h('A complete presentation route'),
 bullet('Start both servers. Open the landing page and explain the platform tabs and 3D illustrations.'),
 bullet('Launch the demo. Filter Overview by one branch and compare Products &amp; branches.'),
 bullet('Open Data management and explain upload, mapping, validation and confirmation.'),
 bullet('Review Customers and Inventory. Run a forecast and read its error measures.'),
 bullet('Read a Decision center signal, ask the assistant a question and calculate a what-if scenario.'),
 bullet('Download a report, show workspace settings, sign out, and stop both terminals with Ctrl+C.'),
 h('Important data meanings'),
 p('Returned order lines contribute zero revenue, cost and units but still affect order counting. Gross profit does not include tax, discounts, partial refunds, rent or salaries. An order with any returned line is counted in the return rate. Blank branches and categories become Main and Uncategorized.'),
 h('Keep your work'),
 p('Restarting the local servers normally keeps the SQLite data. To copy the local database safely, stop the backend first and preserve businessiq.db. A new online PostgreSQL database is separate from this file.'),
 p('Reference: the current application code, README.md and docs/WALKTHROUGH.md. The backend workflow tests passed during connection troubleshooting. Browser visual review remains pending.','SmallB'))
]

if __name__=='__main__':
    write('BusinessIQ_Deployment_Guide.pdf','Vercel + Render deployment',deploy)
    write('BusinessIQ_Local_Start_and_Walkthrough.pdf','Local start + complete walkthrough',local)
