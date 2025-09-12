import socket  # noqa: F401


def main():
    # You can use print statements as follows for debugging, they'll be visible when running tests.
    print("Logs from your program will appear here!")

    # Uncomment this to pass the first stage
    #
    server_socket = socket.create_server(("localhost", 6379), reuse_port=True)
    client_socket, address = server_socket.accept()

    while True:
        request: bytes = client_socket.recv(1024)
        if not request:
            break

        data: str = request.decode("utf-8")
        # Handle RESP protocol - PING command comes as "*1\r\n$4\r\nPING\r\n"
        if "ping" in data.lower():
            client_socket.sendall(b"+PONG\r\n")

    client_socket.close()
    server_socket.close()


if __name__ == "__main__":
    main()
