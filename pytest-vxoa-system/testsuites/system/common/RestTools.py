###############################################
# Eric Kundels Python Gui and framework
###############################################
import urllib.request, urllib.parse, urllib.error
import urllib.request, urllib.error, urllib.parse
import json
###############################################

class RestTools:
    URLBASE = "/rest/json"
    CT_JSON = 'application/json'
    sessCookies = {}    # Session cookies for all logged in appliances
    #ipAddr = '<redacted-ip>'

    def __init__(self, IpAddr, UserName, PassWord):

        self.ipAddr = IpAddr
        self.User = UserName
        self.Passwd = PassWord

    def restLogin(self, username = None, password = None):
        if username is None:
            username = self.User
        if password is None:
            password = self.Passwd
        url = "http://" + self.ipAddr + self.URLBASE + "/login?user=" + username + "&password=" + password
        request = urllib.request.Request(url)
        response = urllib.request.urlopen(request)
        data = response.read()
        # logger.info(response.info().dict)
        cookie = response.info().dict['set-cookie']
        cookieArr = str.split(cookie, ';')
        cookie = cookieArr[0]
        self.sessCookies[self.ipAddr] = cookie
        
        #logger.info("Rest Login " + self.ipAddr + ": " + username + "/" + password + ", " + cookie + ", " + data)
        return cookie

    def _urlopenRaw(self, request):
        connection = urllib.request.urlopen(request)
        content = connection.read()
        return {"connection": connection, "content": content}

    #
    # Perform a REST GET on a resource and in return get a raw response.
    #
    def restGetCommand(self, resource):
        if self.ipAddr is None:
            return
        url = "https://" + self.ipAddr + self.URLBASE + resource

        request = urllib.request.Request(url, None, {'Content-Type': self.CT_JSON})
        request.add_header('Cookie', self.sessCookies[self.ipAddr])
        return self._urlopenRaw(request)

        
    #
    # Perform a REST POST on a resource and in return get a raw response.
    #
    def restPostCommand(self, resource, data):
        if self.ipAddr is None:
            return
            
        url = "https://" + self.ipAddr + self.URLBASE + resource
        data = json.dumps(data)

        request = urllib.request.Request(url, None, {'Content-Type': self.CT_JSON})
        request.add_header('Cookie', self.sessCookies[self.ipAddr])
        return self._urlopenRaw(request)
    
    #
    # Perform a REST Logout. If IP is not given, it'll pick the first IP on the SPS list
    #
    def restLogout(self):
        url = "http://" + self.ipAddr + self.URLBASE + "/logout"
        request = urllib.request.Request(url)
        request.add_header('Cookie', self.sessCookies[self.ipAddr])
        response = urllib.request.urlopen(request)
        data = response.read()
        # logger.info(response.info().headers)
        #logger.info("Rest Logout " + self.ipAddr + " " + data)
