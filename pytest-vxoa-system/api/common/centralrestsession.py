import json
import ssl
import urllib.request, urllib.error, urllib.parse
import time
import logging
import re
import os
# from pycentral.base import ArubaCentralBase


logger = logging.getLogger(__name__)
ssl._create_default_https_context = ssl._create_unverified_context
USERNAME = os.environ.get("CENTRAL_USERNAME", "automation@example.com")
PASSWORD = os.environ.get("CENTRAL_PASSWORD", "<set-password>")
CLIENT_ID = os.environ.get("CENTRAL_CLIENT_ID", "<set-client-id>")
CLIENT_SECRET = os.environ.get("CENTRAL_CLIENT_SECRET", "<set-client-secret>")
CUSTOMER_ID = os.environ.get("CENTRAL_CUSTOMER_ID", "<set-customer-id>")
# BASE_URL = "https://internal-apigw.central.arubanetworks.com"
BASE_URL = os.environ.get("CENTRAL_BASE_URL", "https://central.example.com")

# Example: https://portal.example.com/portal/apis/rest/generateSignedChallengeResponse?apiKey=<portal-api-key>
class CentralRestURL(object):
    ACCOUNT = 'account/'
    APPLIANCE_ACCOUNT = 'appliance/?account=%s'
    APPLIANCE_ID = 'appliance/%s'
    LOGIN = '/oauth2/authorize/central/api/login?client_id='
    AUTHORIZE = '/oauth2/authorize/central/api?client_id=%s&response_type=code&scope=all'
    ACCESS_TOKEN = '/oauth2/token'
    LOGOUT = '/platform/rbac/v1/oauth/logout'
    PROVISIONED_APPLIANCE = 'provisioned/appliance/'
    PROVISIONED_APPLIANCE_ACCOUNT = 'provisioned/appliance/?account=%s'
    PROVISIONED_APPLIANCE_ID = 'provisioned/appliance/%s'
    SHELL_ACCESS = 'generateSignedChallengeResponse?apiKey=%s'
    GROUPS = 'configuration/v2/groups'
    
def createCentralRestSession():
    url = BASE_URL + CentralRestURL.LOGIN +CLIENT_ID
    data = json.dumps({"username": USERNAME,"password": PASSWORD}).encode('utf-8')
    request = urllib.request.Request(url, data, {'Content-Type':'application/json'})
    response = urllib.request.urlopen(request)
    # setcookie = response.info().dict['set-cookie']
    setcookie = ""
    for item in response.headers.items():
        if "Set-Cookie" in item:
            setcookie = setcookie + "," + item[1]
    if "csrftoken" in setcookie:
        centralcsrftoken = re.findall(r'csrftoken=(.*?);', setcookie)[0]
        centralsessionid = re.findall(r'session=(.*?);', setcookie)[0]
        cookie = "csrftoken=" + centralcsrftoken + ";" + "session=" + centralsessionid + ";"
    else:
        cookie = setcookie
    logger.info("Login to Central Rest. Cookie: %s" % cookie)
    auth_code = centralAuthorizeCode(centralcsrftoken,centralsessionid,cookie)
    access_token = centralAcquireAccesToken(auth_code)
    return access_token

def centralAcquireAccesToken(auth_code):

    url = BASE_URL + CentralRestURL.ACCESS_TOKEN
    data = json.dumps({"client_id": CLIENT_ID,"client_secret": CLIENT_SECRET,"grant_type": "authorization_code","code": auth_code['auth_code']}).encode('utf-8')
    logger.info("Post data to Portal Rest. URL:%s. Cookie:%s. Data:%s." % (url, auth_code, data))
    request = urllib.request.Request(url, data, {'Content-Type': 'application/json'})
    response = urllib.request.urlopen(request)
    results = json.loads(response.read().decode())
    return results

def centralAuthorizeCode(centralcsrftoken,centralsessionid,cookie):

    url = BASE_URL + CentralRestURL.AUTHORIZE % (CLIENT_ID)
    data = json.dumps({"customer_id": CUSTOMER_ID}).encode('utf-8')
    logger.info("Post data to Portal Rest. URL:%s. Cookie:%s. Data:%s." % (url, cookie, data))
    request = urllib.request.Request(url, data, {'Content-Type': 'application/json'})
    request.add_header('Cookie', f"session={centralsessionid}")
    request.add_header('X-CSRF-Token', centralcsrftoken)
    response = urllib.request.urlopen(request)
    results = json.loads(response.read().decode())
    return results

def closeCentralRestSession(access_token):
    url = BASE_URL + CentralRestURL.LOGOUT
    request = urllib.request.Request(url)
    request.add_header('Authorization', f"Bearer {access_token}")
    request.add_header('Content-Type', 'application/json')
    response = urllib.request.urlopen(request)
    results = json.loads(response.read().decode())
    logger.info("Logout Central Rest.")


def getCentralRestSession(tail_url,):
    token = createCentralRestSession()
    url = BASE_URL + '/configuration/v2/groups?limit=20&offset=0'
    access_token = token['access_token']
    logger.info("Get data from Portal Rest. URL:%s. data:%s." % (url, access_token))
    request = urllib.request.Request(url)
    request.add_header('Authorization', f"Bearer {access_token}")
    request.add_header('Content-Type', 'application/json')
    response = urllib.request.urlopen(request)
    results = json.loads(response.read().decode())
    # closeCentralRestSession(access_token)
    return results

def postCentralRestSession(tail_url, post_data, decode=True):
    token = createCentralRestSession()
    url = BASE_URL + tail_url
    access_token = token['access_token']
    logger.info("Get data from Portal Rest. URL:%s. data:%s." % (url, access_token))
    data = json.dumps(post_data).encode('utf-8')
    logger.info("Post data to Portal Rest. URL:%s. Cookie:%s. Data:%s." % (url, token, data))
    request = urllib.request.Request(url, data)
    request.add_header('Authorization', f"Bearer {access_token}")
    request.add_header('Content-Type', 'application/json')
    response = urllib.request.urlopen(request)
    if decode:
        response_read = response.read().decode()
        try:
            results = json.loads(response_read)
        except Exception as e:
            results = ""
    else:
        response_read = response.read()
        results = response_read
    return results
