import time
import logging
import urllib.request, urllib.error, urllib.parse
import json
import re
logger = logging.getLogger(__name__)


class ZscalerRest(object):
    PORTAL_NAME = "admin.example.com"
    USERNAME = "automation@example.com"
    PASSWORD = "<set-password>"
    ORIG_KEY = "<set-api-key>"
    DOMAIN_NAME = "example.com"
    BASEURL = "https://admin.example.com/api/v1/"
    COOKIE = None
    KEY = None
    NOW = None
    ZS_CUSTOM_CODE = None
    AUTHENTICATEDSESSION = "authenticatedSession"
    LOCATIONS = "locations"
    STATUS = "status"
    STATUS_ACTIVATE = "status/activate"
    SUB_LOCATIONS = "locations/%s/sublocations"
    VPN_CREDENTIALS = "vpnCredentials"


class zscalerTools(object):

    def postZscalerSession(self, url_tail, data):
        url = ZscalerRest.BASEURL + url_tail
        data = json.dumps(data).encode('utf-8')
        logger.info("Post data to Zscaler. URL: %s, data: %s." % (url, data))
        request = urllib.request.Request(url, data, {'Content-Type': 'application/json'})
        if ZscalerRest.COOKIE != None:
            request.add_header('Cookie', ZscalerRest.COOKIE)
        response = urllib.request.urlopen(request)
        cookie = response.info().get_all('Set-Cookie') if ZscalerRest.COOKIE == None else ZscalerRest.COOKIE
        return cookie[0]

    def getZscalerSession(self, url_tail):
        url = ZscalerRest.BASEURL + url_tail
        logger.info("Get data from Zscaler. URL: %s." % url)
        request = urllib.request.Request(url)
        request.add_header('Content-Type', 'application/json')
        request.add_header('Cookie', ZscalerRest.COOKIE)
        response = urllib.request.urlopen(request)
        json_resp = json.loads(response.read())
        return json_resp

    def deleteZscalerSession(self, url_tail):
        url = ZscalerRest.BASEURL + url_tail
        logger.info("Delete data from Zscaler. URL: %s." % url)
        request = urllib.request.Request(url)
        request.add_header('Cookie', ZscalerRest.COOKIE)
        request.add_header('Content-Type', 'application/json')
        logger.info(request.headers)
        request.get_method = lambda: 'DELETE'
        response = urllib.request.urlopen(request)
        resp = response.read()
        try:
            json_resp = json.loads(resp)
            logger.info(json_resp)
            return json_resp
        except:
            logger.info(resp)
            return resp

    def getSubLocations(self):
        locations = self.getZscalerSession(ZscalerRest.LOCATIONS)
        for i,loc in enumerate(locations):
            id = loc['id']
            try:
                sublocations = self.getZscalerSession(ZscalerRest.SUB_LOCATIONS % id)
            except urllib.error.HTTPError as e:
                sublocations = []
            locations[i]['sublocations'] = sublocations
        return locations

    def __obfuscateApiKey(self):
        seed = ZscalerRest.ORIG_KEY
        ZscalerRest.NOW = str(int(time.time() * 1000))
        n = ZscalerRest.NOW[-6:]
        r = str(int(n) >> 1).zfill(6)
        ZscalerRest.KEY = ""
        for i in range(0, len(n), 1):
            ZscalerRest.KEY += seed[int(n[i])]
        for j in range(0, len(r), 1):
            ZscalerRest.KEY += seed[int(r[j]) + 2]

        logger.info("Timestamp:%s Key:%s" % (ZscalerRest.NOW, ZscalerRest.KEY))

    def __getActivateConfigurationStatus(self):
        status = self.getZscalerSession(ZscalerRest.STATUS)
        logger.info("Activate status: %s." % status)
        return status

    def login(self):
        self.__obfuscateApiKey()
        data = {
            "apiKey": ZscalerRest.KEY,
            "username": ZscalerRest.USERNAME,
            "password": ZscalerRest.PASSWORD,
            "timestamp": ZscalerRest.NOW
        }
        logger.info("Login zscaler portal.")
        #data=urllib.parse.urlencode(data).encode("utf-8")
        ZscalerRest.COOKIE = self.postZscalerSession(ZscalerRest.AUTHENTICATEDSESSION, data)

    def activateConfigurationChanges(self):
        status = self.__getActivateConfigurationStatus()
        if status["status"] == "PENDING":
            self.postZscalerSession(ZscalerRest.STATUS_ACTIVATE, {})

    def logout(self):
        logger.info("Logout zscaler session.")
        self.deleteZscalerSession(ZscalerRest.AUTHENTICATEDSESSION)
        ZscalerRest.COOKIE = None