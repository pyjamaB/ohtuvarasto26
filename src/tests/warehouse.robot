*** Settings ***
Library    Process
Library    RequestsLibrary
Library    Collections
Test Setup    Start Warehouse Server
Test Teardown    Stop Warehouse Server

*** Variables ***
${BASE_URL}    http://127.0.0.1:5000
${ROOT_PATH}    ${CURDIR}${/}..${/}..
${APP_PATH}    ${CURDIR}${/}..${/}index.py

*** Test Cases ***
Create Warehouses And Manage Inventory
    &{warehouse}=    Create Dictionary    name=Food    volume=20
    POST On Session    warehouse    /warehouses    data=${warehouse}
    &{second_warehouse}=    Create Dictionary    name=Tools    volume=12
    POST On Session    warehouse    /warehouses    data=${second_warehouse}
    &{add_items}=    Create Dictionary    action=add    quantity=8
    POST On Session    warehouse    /warehouses/0/inventory    data=${add_items}
    &{take_items}=    Create Dictionary    action=remove    quantity=3
    POST On Session    warehouse    /warehouses/0/inventory    data=${take_items}

    ${response}=    GET On Session    warehouse    /
    Should Be Equal As Integers    ${response.status_code}    200
    Should Contain    ${response.text}    Food
    Should Contain    ${response.text}    Inventory: 5.0 / 20.0
    Should Contain    ${response.text}    Tools

Reject Invalid Warehouse And Inventory Requests
    &{invalid_warehouse}=    Create Dictionary    name=${SPACE}    volume=-1
    ${response}=    POST On Session
    ...    warehouse    /warehouses    data=${invalid_warehouse}    expected_status=anything
    Should Be Equal As Integers    ${response.status_code}    400

    &{warehouse}=    Create Dictionary    name=Food    volume=20
    POST On Session    warehouse    /warehouses    data=${warehouse}
    &{invalid_quantity}=    Create Dictionary    action=add    quantity=invalid
    ${response}=    POST On Session
    ...    warehouse    /warehouses/0/inventory    data=${invalid_quantity}    expected_status=anything
    Should Be Equal As Integers    ${response.status_code}    400

    &{invalid_action}=    Create Dictionary    action=edit    quantity=1
    ${response}=    POST On Session
    ...    warehouse    /warehouses/0/inventory    data=${invalid_action}    expected_status=anything
    Should Be Equal As Integers    ${response.status_code}    400

    &{unknown_warehouse}=    Create Dictionary    action=add    quantity=1
    ${response}=    POST On Session
    ...    warehouse    /warehouses/1/inventory    data=${unknown_warehouse}    expected_status=anything
    Should Be Equal As Integers    ${response.status_code}    404

*** Keywords ***
Start Warehouse Server
    Start Process
    ...    python
    ...    ${APP_PATH}
    ...    cwd=${ROOT_PATH}
    ...    stdout=DEVNULL
    ...    stderr=DEVNULL
    ...    alias=warehouse_server
    Create Session    warehouse    ${BASE_URL}    max_retries=0
    Wait Until Keyword Succeeds    10x    1s    GET On Session    warehouse    /

Stop Warehouse Server
    Delete All Sessions
    Terminate Process    warehouse_server
