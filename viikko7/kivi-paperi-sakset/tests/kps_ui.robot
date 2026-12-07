*** Settings ***
Library           SeleniumLibrary
Library           Process
Suite Setup       Start Application
Suite Teardown    Stop Application
Test Setup        Open Game Page
Test Teardown     Close Browser

*** Variables ***
${BASE_URL}       http://127.0.0.1:8000

*** Test Cases ***
Player Versus Player Keeps Score And Shows Round
    ${title}=    Get Text    css=h1
    Should Be Equal    ${title}    Kivi, paperi, sakset
    Select From List By Value    id=pelimuoto    ihminen
    Click Element    css=form[action="/uusi-peli"] button
    ${game_name}=    Get Text    css=h2
    Should Be Equal    ${game_name}    Ihminen vastaan ihminen
    ${second_player_control}=    Get Element Count    id=tokan_siirto
    Should Be Equal As Integers    ${second_player_control}    1

    Select From List By Value    id=ekan_siirto    k
    Select From List By Value    id=tokan_siirto    s
    Click Element    css=form[action="/siirto"] button
    Wait Until Page Contains Element    css=tbody tr    timeout=5s

    ${player_one_score}=    Get Text    css=.score:nth-child(1) strong
    ${player_two_score}=    Get Text    css=.score:nth-child(3) strong
    ${round}=    Get Text    css=tbody tr
    Should Be Equal As Integers    ${player_one_score}    1
    Should Be Equal As Integers    ${player_two_score}    0
    Should Contain    ${round}    Kivi
    Should Contain    ${round}    Sakset
    Should Contain    ${round}    Pelaaja 1 voitti

    Click Element    css=form[action="/lopeta"] button
    Wait Until Page Contains Element    css=h2    timeout=5s
    ${new_game_prompt}=    Get Text    css=h2
    Should Be Equal    ${new_game_prompt}    Aloita uusi peli

Simple AI Plays In The Browser
    Select From List By Value    id=pelimuoto    tekoaly
    Click Element    css=form[action="/uusi-peli"] button
    ${second_player_control}=    Get Element Count    id=tokan_siirto
    Should Be Equal As Integers    ${second_player_control}    0

    Select From List By Value    id=ekan_siirto    k
    Click Element    css=form[action="/siirto"] button
    Wait Until Page Contains Element    css=tbody tr    timeout=5s

    ${computer_score}=    Get Text    css=.score:nth-child(3) strong
    ${round}=    Get Text    css=tbody tr
    Should Be Equal As Integers    ${computer_score}    1
    Should Contain    ${round}    Kivi
    Should Contain    ${round}    Paperi
    Should Contain    ${round}    Tietokone voitti

Improved AI Plays In The Browser
    Select From List By Value    id=pelimuoto    parempi_tekoaly
    Click Element    css=form[action="/uusi-peli"] button
    ${game_name}=    Get Text    css=h2
    Should Be Equal    ${game_name}    Parannettu tekoäly

    Select From List By Value    id=ekan_siirto    p
    Click Element    css=form[action="/siirto"] button
    Wait Until Page Contains Element    css=tbody tr    timeout=5s

    ${player_score}=    Get Text    css=.score:nth-child(1) strong
    ${round}=    Get Text    css=tbody tr
    Should Be Equal As Integers    ${player_score}    1
    Should Contain    ${round}    Paperi
    Should Contain    ${round}    Kivi
    Should Contain    ${round}    Pelaaja 1 voitti

*** Keywords ***
Start Application
    Start Process    uv    run    python    src/index.py
    ...    cwd=${CURDIR}/..
    ...    alias=flask-app
    ...    stdout=${OUTPUT DIR}${/}flask.log
    ...    stderr=STDOUT
    Wait Until Keyword Succeeds    20 sec    500 ms    Application Should Be Ready

Application Should Be Ready
    ${status}=    Evaluate
    ...    __import__("urllib.request", fromlist=["urlopen"]).urlopen("${BASE_URL}", timeout=1).status
    Should Be Equal As Integers    ${status}    200

Stop Application
    Terminate Process    flask-app

Open Game Page
    ${options}=    Evaluate    __import__("selenium.webdriver", fromlist=["ChromeOptions"]).ChromeOptions()
    Call Method    ${options}    add_argument    --headless
    Call Method    ${options}    add_argument    --no-sandbox
    Call Method    ${options}    add_argument    --disable-dev-shm-usage
    Open Browser    ${BASE_URL}    chrome    options=${options}
    Wait Until Page Contains Element    css=h1    timeout=10s
