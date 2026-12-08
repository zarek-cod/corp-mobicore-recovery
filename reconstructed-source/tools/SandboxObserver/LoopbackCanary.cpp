#include <WinSock2.h>
#include <cstdlib>

int main(int argc, char **argv)
{
    if (argc != 3) return 2;
    const int port = std::atoi(argv[2]);
    if (port < 1 || port > 65535) return 2;
    WSADATA data{};
    if (WSAStartup(MAKEWORD(2, 2), &data) != 0) return 62;
    const SOCKET client = socket(AF_INET, SOCK_STREAM, IPPROTO_TCP);
    if (client == INVALID_SOCKET) {
        const int result = WSAGetLastError() == WSAEACCES ? 60 : 62;
        WSACleanup();
        return result;
    }
    unsigned long nonblocking = 1;
    if (ioctlsocket(client, FIONBIO, &nonblocking) != 0) {
        closesocket(client);
        WSACleanup();
        return 62;
    }
    sockaddr_in address{};
    address.sin_family = AF_INET;
    address.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
    address.sin_port = htons(static_cast<unsigned short>(port));
    int result = 62;
    if (connect(client, reinterpret_cast<sockaddr *>(&address), sizeof(address)) == 0) {
        result = 61;
    } else {
        const int error = WSAGetLastError();
        if (error == WSAEACCES) result = 60;
        if (error == WSAEWOULDBLOCK) {
            fd_set writable, failed;
            FD_ZERO(&writable);
            FD_ZERO(&failed);
            FD_SET(client, &writable);
            FD_SET(client, &failed);
            timeval timeout{2, 0};
            const int selected = select(0, nullptr, &writable, &failed, &timeout);
            if (selected == 0) result = 63;
            if (selected > 0) {
                int status = 0;
                int length = sizeof(status);
                if (getsockopt(client, SOL_SOCKET, SO_ERROR, reinterpret_cast<char *>(&status), &length) == 0) {
                    if (status == 0 && FD_ISSET(client, &writable)) result = 61;
                    if (status == WSAEACCES) result = 60;
                }
            }
        }
    }
    closesocket(client);
    WSACleanup();
    return result;
}
