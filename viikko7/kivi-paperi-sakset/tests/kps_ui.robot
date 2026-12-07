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
    Wait Until Page Contains Element    id=ekan_siirto    timeout=5s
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

    ${round_count}=    Set Variable    1
    FOR    ${opponent_move}    IN    p    s    p    s
        Select From List By Value    id=ekan_siirto    k
        Select From List By Value    id=tokan_siirto    ${opponent_move}
        Click Element    css=form[action="/siirto"] button
        ${round_count}=    Evaluate    ${round_count} + 1
        Wait For Round Count    ${round_count}
    END

    ${player_one_score}=    Get Text    css=.score:nth-child(1) strong
    ${player_two_score}=    Get Text    css=.score:nth-child(3) strong
    ${game_over_count}=    Get Element Count    css=.game-over
    ${move_form_count}=    Get Element Count    css=form[action="/siirto"]
    Should Be Equal As Integers    ${player_one_score}    3
    Should Be Equal As Integers    ${player_two_score}    2
    Should Be Equal As Integers    ${game_over_count}    0
    Should Be Equal As Integers    ${move_form_count}    1

    FOR    ${opponent_move}    IN    p    s    s
        Select From List By Value    id=ekan_siirto    k
        Select From List By Value    id=tokan_siirto    ${opponent_move}
        Click Element    css=form[action="/siirto"] button
        ${round_count}=    Evaluate    ${round_count} + 1
        Wait For Round Count    ${round_count}
    END

    ${player_one_score}=    Get Text    css=.score:nth-child(1) strong
    ${player_two_score}=    Get Text    css=.score:nth-child(3) strong
    ${game_over}=    Get Text    css=.game-over
    ${move_form_count}=    Get Element Count    css=form[action="/siirto"]
    Should Be Equal As Integers    ${player_one_score}    5
    Should Be Equal As Integers    ${player_two_score}    3
    Should Be Equal    ${game_over}    Peli päättyi. Pelaaja 1 voitti.
    Should Be Equal As Integers    ${move_form_count}    0

    ${status}=    Execute Async Javascript
    ...    const done = arguments[arguments.length - 1];
    ...    fetch("/siirto", {method: "POST", headers: {"Content-Type": "application/x-www-form-urlencoded"}, body: "ekan_siirto=k&tokan_siirto=s"}).then(response => done(response.status));
    Should Be Equal As Integers    ${status}    200
    Reload Page
    Wait Until Page Contains Element    css=.game-over    timeout=5s
    ${player_one_score}=    Get Text    css=.score:nth-child(1) strong
    ${game_over}=    Get Text    css=.game-over
    Should Be Equal As Integers    ${player_one_score}    5
    Should Be Equal    ${game_over}    Peli päättyi. Pelaaja 1 voitti.

    Click Element    css=form[action="/nollaa"] button
    Wait For Score    css=.score:nth-child(1) strong    0
    ${game_name}=    Get Text    css=h2
    ${player_two_score}=    Get Text    css=.score:nth-child(3) strong
    ${round_count}=    Get Element Count    css=tbody tr
    ${move_form_count}=    Get Element Count    css=form[action="/siirto"]
    Should Be Equal    ${game_name}    Ihminen vastaan ihminen
    Should Be Equal As Integers    ${player_two_score}    0
    Should Be Equal As Integers    ${round_count}    0
    Should Be Equal As Integers    ${move_form_count}    1

    Click Element    css=form[action="/lopeta"] button
    Wait Until Page Contains Element    id=pelimuoto    timeout=5s
    ${new_game_prompt}=    Get Text    css=h2
    Should Be Equal    ${new_game_prompt}    Aloita uusi peli

Simple AI Plays In The Browser
    Select From List By Value    id=pelimuoto    tekoaly
    Click Element    css=form[action="/uusi-peli"] button
    Wait Until Page Contains Element    id=ekan_siirto    timeout=5s
    ${second_player_control}=    Get Element Count    id=tokan_siirto
    Should Be Equal As Integers    ${second_player_control}    0

    Select From List By Value    id=ekan_siirto    k
    Click Element    css=form[action="/siirto"] button
    Wait For Score    css=.score:nth-child(3) strong    1

    ${computer_score}=    Get Text    css=.score:nth-child(3) strong
    ${round}=    Get Text    css=tbody tr
    Should Be Equal As Integers    ${computer_score}    1
    Should Contain    ${round}    Kivi
    Should Contain    ${round}    Paperi
    Should Contain    ${round}    Tietokone voitti

    Click Element    css=form[action="/nollaa"] button
    Wait For Score    css=.score:nth-child(3) strong    0
    ${round_count}=    Get Element Count    css=tbody tr
    Should Be Equal As Integers    ${round_count}    0
    Select From List By Value    id=ekan_siirto    k
    Click Element    css=form[action="/siirto"] button
    Wait For Score    css=.score:nth-child(3) strong    1
    ${round}=    Get Text    css=tbody tr
    Should Contain    ${round}    Paperi

Simple AI Ends The Game After Three Wins With A Two-Point Lead
    Select From List By Value    id=pelimuoto    tekoaly
    Click Element    css=form[action="/uusi-peli"] button
    Wait Until Page Contains Element    id=ekan_siirto    timeout=5s
    ${computer_score}=    Set Variable    0

    FOR    ${move}    IN    k    p    s
        Select From List By Value    id=ekan_siirto    ${move}
        Click Element    css=form[action="/siirto"] button
        ${computer_score}=    Evaluate    ${computer_score} + 1
        Wait For Score    css=.score:nth-child(3) strong    ${computer_score}
    END

    ${final_score}=    Get Text    css=.score:nth-child(3) strong
    ${game_over}=    Get Text    css=.game-over
    ${move_form_count}=    Get Element Count    css=form[action="/siirto"]
    Should Be Equal As Integers    ${final_score}    3
    Should Be Equal    ${game_over}    Peli päättyi. Tietokone voitti.
    Should Be Equal As Integers    ${move_form_count}    0

Improved AI Plays In The Browser
    Select From List By Value    id=pelimuoto    parempi_tekoaly
    Click Element    css=form[action="/uusi-peli"] button
    Wait Until Page Contains Element    id=ekan_siirto    timeout=5s
    ${game_name}=    Get Text    css=h2
    Should Be Equal    ${game_name}    Parannettu tekoäly

    Select From List By Value    id=ekan_siirto    p
    Click Element    css=form[action="/siirto"] button
    Wait For Score    css=.score:nth-child(1) strong    1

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

Wait For Score
    [Arguments]    ${locator}    ${score}
    Wait Until Keyword Succeeds
    ...    5 sec
    ...    100 ms
    ...    Element Text Should Be
    ...    ${locator}
    ...    ${score}

Wait For Round Count
    [Arguments]    ${expected_count}
    Wait Until Keyword Succeeds
    ...    5 sec
    ...    100 ms
    ...    Round Count Should Be
    ...    ${expected_count}

Round Count Should Be
    [Arguments]    ${expected_count}
    ${actual_count}=    Get Element Count    css=tbody tr
    Should Be Equal As Integers    ${actual_count}    ${expected_count}
