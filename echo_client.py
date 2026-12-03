import socket
import ipaddress

QUERIES = [
    "What is the average moisture inside our kitchen fridges in the past hours, week and month?",
    "What is the average water consumption per cycle across our smart dishwashers in the past hour, week and month?",
    "Which house consumed more electricity in the past 24 hours, and by how much?",
]


def main():
    # Get the server's IP address and port from the user
    ip_addr = input("Server IP Address: ")
    port = input("Server Port: ")

    # Make sure the IP address and port are valid
    try:
        ipaddress.ip_address(ip_addr)
        port = int(port)
    except ValueError:
        print("Error: invalid IP address or port number.")
        return

    # Create the socket and connect
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        s.connect((ip_addr, port))
    except (OSError, OverflowError):
        print("Error: could not connect to the server. Check the IP address and port.")
        return

    print("\nConnected to server\n")
    print("\nSupported queries:")
    for q in QUERIES:
        print(" -", q)

    # Send queries
    while True:
        message = input("\nQuery (type 'quit' to exit): ").strip()
        if message == "quit":
            break
        if not message:
            continue

        # Only the three supported queries get sent to the server
        if message not in QUERIES:
            print("Sorry, this query cannot be processed. Please try one of the supported queries.")
            continue

        s.sendall(message.encode("utf-8"))
        response = s.recv(4096).decode("utf-8")
        print("\n" + response)

    s.close()


if __name__ == "__main__":
    main()
