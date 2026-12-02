import socket

# Accepted queries
QUERIES = [
    "What is the average moisture inside our kitchen fridges in the past hours, week and month?",
    "What is the average water consumption per cycle across our smart dishwashers in the past hour, week and month?",
    "Which house consumed more electricity in the past 24 hours, and by how much?",
]


def moisture_query():
    return "not connected to the database yet"


def water_query():
    return "not connected to the database yet"


def electricity_query():
    return "not connected to the database yet"


def handle_query(message):
    if message == QUERIES[0]:
        return moisture_query()
    if message == QUERIES[1]:
        return water_query()
    if message == QUERIES[2]:
        return electricity_query()
    return "Sorry, this query cannot be processed. Please try one of the supported queries."


def main():
    # Get the port
    try:
        port = int(input("Port to listen on: "))
    except ValueError:
        print("Error: invalid port number.")
        return

    # Create the socket
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        s.bind(("0.0.0.0", port))
    except (OSError, OverflowError):
        print("Error: invalid port")
        return
    s.listen(5)
    print(f"Server listening on port {port}...")

    # Accept clients
    while True:
        conn, addr = s.accept()
        print("Connected by", addr)

        # Receive queries and send back the answer
        while True:
            data = conn.recv(1024)
            if not data:
                break
            message = data.decode("utf-8")
            print("Received:", message)
            conn.sendall(handle_query(message).encode("utf-8"))

        print("Client disconnected")
        conn.close()


if __name__ == "__main__":
    main()