# Assignment 8: Distributed End-to-End IoT System


## Intro
For this assignment me and my partner connected our two smart homes from the last assignment into one system with DataNiz and neonDB. We each have our own DataNiz devices and neonDB database. By sharing our topics to eachother our databases now have our respective houses full history and some of our partenrs. The updated client and server from assignment 5 can now be used to query both our databases to build a response.

## Setup
Youll need to intall python 3.10 and the following two packages with pip install

- psycopg-binary
- dotenv

## Running the server and client

run python echo_server.py and enter the port you would like to listen on "5000 for example"

then run python echo_client.py in a seperate terminal and type the local ip address 127.0.0.1 and the same port the client is listening on

The client accepts the following three queries and will not send a message to the server for anything else

    "What is the average moisture inside our kitchen fridges in the past hours, week and month?"
    "What is the average water consumption per cycle across our smart dishwashers in the past hour, week and month?"
    "Which house consumed more electricity in the past 24 hours, and by how much?"

## How it gets data

Every time a sensor sends a reading DataNiz saves it as a row in the sensor_data_virtual table. The actual sensor value is inside the payload column as JSON, along with the asset_uid of the board that sent it.

The server connects to NeonDB with psycopg2 and only pulls the rows for the boards it needs. For the moisture question for example it only grabs rows from boards that have a moisture sensor. It also caches results for 5 minutes, so asking the same thing twice in a row doesn't query the database again.

## Distrubuted query

My server always checks database A (Jack's) first. Since we turned on sharing, my database also gets database B (Simran's) new readings which in some cases might be all it needs. But if a question covers a time before sharing it will also connect to database B and grab the missing data

## Query completeness

We saved the time we started sharing in config.py ("2026-12-02T18:19:00-08:00") which can be used by the server to identify whether it needs to query both databases or if database A will have everything it needs

## DataNiz metadata

Each reading comes with an asset_uid that identifies the board it came from. We put every board from both houses in devices.json which stores a mapping to which house it belongs to what kind of sensor it is and what the value is called in the payload.

We needed this because our setups are different. House A has a topic for which device while House B has one topic for all devices, our sensors are names differently, and soem boards in House B send three sensor values in one message

## Calculations

For moisture the sensors already send the value we need as a percentage so no conversion was needed there. 

For water we treat each dishwasher reading as the liters used in a cycle and convert to gallons by dividing by 3.785

For electricity each was reading was in amps so we found the conversion for kWh which is amps x 120V x (1/60 HR) / 1000 and added up for each house
