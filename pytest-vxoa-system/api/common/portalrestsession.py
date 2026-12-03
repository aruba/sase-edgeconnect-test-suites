import json
import ssl
import urllib.request, urllib.error, urllib.parse
import time
import logging
import re
import os
logger = logging.getLogger(__name__)
ssl._create_default_https_context = ssl._create_unverified_context
PORTAL_BASE_URL = os.environ.get('PORTAL_BASE_URL', 'https://portal.example.com/portal/apis/rest/')
PORTAL_EMAIL = os.environ.get('PORTAL_EMAIL', 'automation@example.com')
PORTAL_PASSWORD = os.environ.get('PORTAL_PASSWORD', '<set-password>')
# Example: https://portal.example.com/portal/apis/rest/generateSignedChallengeResponse?apiKey=<portal-api-key>
class PortalRestURL(object):
    ACCOUNT = 'account/'
    APPLIANCE_ACCOUNT = 'appliance/?account=%s'
    APPLIANCE_ID = 'appliance/%s'
    LOGIN = 'login'
    LOGOUT = 'logout'
    PROVISIONED_APPLIANCE = 'provisioned/appliance/'
    PROVISIONED_APPLIANCE_ACCOUNT = 'provisioned/appliance/?account=%s'
    PROVISIONED_APPLIANCE_ID = 'provisioned/appliance/%s'
    SHELL_ACCESS = 'generateSignedChallengeResponse?apiKey=%s'
    IDPS_SIGNATURE_ID = 'ipsIdsSignatureSets'
    IDPS_SIGNATURE_DOWNLOAD = 'files/ipsIdsSignatureSet/download?id=%s'
    
def createPortalRestSession():
    url = PORTAL_BASE_URL + PortalRestURL.LOGIN
    data = json.dumps({"email": PORTAL_EMAIL, "password": PORTAL_PASSWORD, "mfaCode": ""}).encode('utf-8')
    request = urllib.request.Request(url, data, {'Content-Type':'application/json'})
    response = urllib.request.urlopen(request)
    # setcookie = response.info().dict['set-cookie']
    setcookie = ""
    for item in response.headers.items():
        if "Set-Cookie" in item:
            setcookie = setcookie + "," + item[1]
    if "portalCsrfToken" in setcookie:
        portalcsrftoken = re.findall(r'portalCsrfToken=(.*?);', setcookie)[0]
        portalsessionid =  re.findall(r'portalSessionId=(.*?);', setcookie)[0]
        cookie = "portalCsrfToken=" + portalcsrftoken + ";" + "portalSessionId=" + portalsessionid + ";"
    else:
        cookie = setcookie
    logger.info("Login to Portal Rest. Cookie: %s" % cookie)
    return cookie

def closePortalRestSession(cookie):
    url = PORTAL_BASE_URL + PortalRestURL.LOGOUT
    request = urllib.request.Request(url)
    request.add_header('Cookie', cookie)
    request.add_header('Content-Type', 'application/json; charset=utf-8')
    response = urllib.request.urlopen(request)
    logger.info("Logout Portal Rest.")

def getPortalRestSession(tail_url):
    cookie = createPortalRestSession()
    timestr = '_=%s' % int(time.time() * 1000)
    url = PORTAL_BASE_URL + tail_url + '&' + timestr if '?' in tail_url else PORTAL_BASE_URL + tail_url + '?' + timestr
    logger.info("Get data from Portal Rest. URL:%s. Cookie:%s." % (url, cookie))
    request = urllib.request.Request(url)
    request.add_header('Cookie', cookie)
    if "portalCsrfToken" in cookie:
        portalcsrftoken = re.findall(r'portalCsrfToken=(.*?);', cookie)[0]
        request.add_header('X-XSRF-Token', portalcsrftoken)
        request.add_header('Content-Type', 'application/json; charset=utf-8')
    response = urllib.request.urlopen(request)
    results = json.loads(response.read().decode())
    closePortalRestSession(cookie)
    return results

def postPortalRestSession(tail_url, post_data, decode=True):
    cookie = createPortalRestSession()
    timestr = '_=%s' % int(time.time() * 1000)
    url = PORTAL_BASE_URL + tail_url + '&' + timestr if '?' in tail_url else PORTAL_BASE_URL + tail_url + '?' + timestr
    data = json.dumps(post_data).encode('utf-8')
    logger.info("Post data to Portal Rest. URL:%s. Cookie:%s. Data:%s." % (url, cookie, data))
    request = urllib.request.Request(url, data, {'Content-Type':'application/json','Cookie':cookie})
    if "portalCsrfToken" in cookie:
        portalcsrftoken = re.findall(r'portalCsrfToken=(.*?);', cookie)[0]
        request.add_header('Cookie', cookie)
        request.add_header('X-XSRF-Token', portalcsrftoken)
        request.add_header('Content-Type', 'application/json; charset=utf-8')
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
    closePortalRestSession(cookie)
    return results

def putPortalRestSession(tail_url, put_data):
    cookie = createPortalRestSession()
    timestr = '_=%s' % int(time.time() * 1000)
    url = PORTAL_BASE_URL + tail_url + '&' + timestr if '?' in tail_url else PORTAL_BASE_URL + tail_url + '?' + timestr
    data = json.dumps(put_data).encode('utf-8')
    logger.info("Put data to Portal Rest. URL:%s. Cookie:%s. Data:%s." % (url, cookie, data))
    request = urllib.request.Request(url, data, {'Content-Type':'application/json','Cookie':cookie})
    if "portalCsrfToken" in cookie:
        portalcsrftoken = re.findall(r'portalCsrfToken=(.*?);', cookie)[0]
        request.add_header('Cookie', cookie)
        request.add_header('X-XSRF-Token', portalcsrftoken)
        request.add_header('Content-Type', 'application/json; charset=utf-8')
    request.get_method = lambda: 'PUT'
    response = urllib.request.urlopen(request)
    closePortalRestSession(cookie)
    
def deletePortalRestSession(tail_url):
    cookie = createPortalRestSession()
    timestr = '_=%s' % int(time.time() * 1000)
    url = PORTAL_BASE_URL + tail_url + '&' + timestr if '?' in tail_url else PORTAL_BASE_URL + tail_url + '?' + timestr
    logger.info("Delete data from Portal Rest. URL:%s. Cookie:%s." % (url, cookie))
    request = urllib.request.Request(url)
    request.add_header('Cookie', cookie)
    if "portalCsrfToken" in cookie:
        portalcsrftoken = re.findall(r'portalCsrfToken=(.*?);', cookie)[0]
        request.add_header('X-XSRF-Token', portalcsrftoken)
        request.add_header('Content-Type', 'application/json; charset=utf-8')
    request.get_method = lambda: 'DELETE'
    response = urllib.request.urlopen(request)
    closePortalRestSession(cookie)

class PortalRest(object):
    
    def decommissionAll(self, account):
        try:
            active_appliances = self.activeAppliances(account)
            for app in active_appliances:
                postPortalRestSession(PortalRestURL.APPLIANCE_ID % app['_id'] + "/decommission", {"decommissioned":True})
        except Exception as e:
            logger.error('HTTPError: Need to delete the data of GMS from decommission list.')

    def activeAppliances(self, account):
        acc = getPortalRestSession(PortalRestURL.ACCOUNT)
        acc_id = [x for x in acc if x['name'] == account][0]['_id']
        appliances = getPortalRestSession(PortalRestURL.APPLIANCE_ACCOUNT % acc_id)
        active_appliances = [x for x in appliances if not x['decommissioned'] and not x['isGms']]
        return  active_appliances

    def modifyAccount(self, account, data):
        acc = getPortalRestSession(PortalRestURL.ACCOUNT)
        acc_id = [x for x in acc if x['name'] == account][0]['_id']
        tail_url = PortalRestURL.ACCOUNT + acc_id + '?modify=true'
        return postPortalRestSession(tail_url, data)

    def disapproveAll(self, account):
        for app in self.activeAppliances(account):
            postPortalRestSession(PortalRestURL.APPLIANCE_ID % app['_id'], {"enabled":False})

    def getLicenseUsage(self, account):
        acc = getPortalRestSession(PortalRestURL.ACCOUNT)
        info = [x for x in acc if x['name'] == account][0]
        usage = 'No Data'
        if info['licenses']['fx']['enable']:
            usage = 'Mini %s/%s,Base %s/%s,Plus %s/%s,Boost %s/%s' % (info['licenseState']['fx']['numMini'], info['licenses']['fx']['mini'],
                                                                      info['licenseState']['fx']['numBase'], info['licenses']['fx']['base'],
                                                                      info['licenseState']['fx']['numPlus'], info['licenses']['fx']['plus'],
                                                                      info['licenseState']['fx']['numBoost']/100000, info['licenses']['fx']['boost']/100000,)
        return usage
        
    def getTierLicenseUsage(self, account):
        acc = getPortalRestSession(PortalRestURL.ACCOUNT)
        info = [x for x in acc if x['name'] == account][0]
        usage = 'No Data'
        if info['licenses']['fx']['enable']:
            num_tier = info['licenseState']['fx']['numTier']
            u50m = num_tier['50000'] if '50000' in num_tier else 0
            u200m = num_tier['200000'] if '200000' in num_tier else 0
            u500m = num_tier['500000'] if '500000' in num_tier else 0
            u1g = num_tier['1000000'] if '1000000' in num_tier else 0
            u2g = num_tier['2000000'] if '2000000' in num_tier else 0
            u1t = num_tier['1000000000'] if '1000000000' in num_tier else 0
            usage = '50M %s/%s, 200M %s/%s, 500M %s/%s, 1G %s/%s, 2G %s/%s, Unlimited %s/%s, Boost %s/%s' % (
                     u50m,  info['licenses']['fx']['tier']['50000']['count'],
                     u200m, info['licenses']['fx']['tier']['200000']['count'],
                     u500m, info['licenses']['fx']['tier']['500000']['count'],
                     u1g,   info['licenses']['fx']['tier']['1000000']['count'],
                     u2g,   info['licenses']['fx']['tier']['2000000']['count'],
                     u1t,   info['licenses']['fx']['tier']['1000000000']['count'],
                     info['licenseState']['fx']['numBoost']/100000, info['licenses']['fx']['boost']/100000)
        return usage
        
    def deleteAppliancesBySerial(self, account, serial):
        acc = getPortalRestSession(PortalRestURL.ACCOUNT)
        acc_id = [x for x in acc if x['name'] == account][0]['_id']
        appliances = getPortalRestSession(PortalRestURL.APPLIANCE_ACCOUNT % acc_id)
        for app in [x for x in appliances if x['serial'] == serial]:
            deletePortalRestSession(PortalRestURL.APPLIANCE_ID % app['uuid'])
    
    def deleteProvisionAppliancesBySerial(self, account, serial):
        acc = getPortalRestSession(PortalRestURL.ACCOUNT)
        acc_id = [x for x in acc if x['name'] == account][0]['_id']
        appliances = getPortalRestSession(PortalRestURL.PROVISIONED_APPLIANCE_ACCOUNT % acc_id)
        for app in [x for x in appliances if x['serial'] == serial]:
            deletePortalRestSession(PortalRestURL.PROVISIONED_APPLIANCE_ID % app['_id'])
    
    def addProvisionAppliances(self, account, serials):
        acc = getPortalRestSession(PortalRestURL.ACCOUNT)
        acc_id = [x for x in acc if x['name'] == account][0]['_id']
        postPortalRestSession(PortalRestURL.PROVISIONED_APPLIANCE, {"serials":serials,"account":acc_id})
    def activeGmss(self, account):
        acc = getPortalRestSession(PortalRestURL.ACCOUNT)
        acc_id = [x for x in acc if x['name'] == account][0]['_id']
        gmss = getPortalRestSession(PortalRestURL.APPLIANCE_ACCOUNT % acc_id)
        active_gmss = [x for x in gmss if not x['decommissioned'] and x['isGms']]
        return active_gmss

    def approveAll(self, account):
        for gms in self.activeGmss(account):
            postPortalRestSession(PortalRestURL.APPLIANCE_ID % gms['_id'], {"enabled": True, "manuallyEnabled": True})

    def decommissionAllGMS(self, account):
        try:
            active_gmss = self.activeGmss(account)
            for gms in active_gmss:
                postPortalRestSession(PortalRestURL.APPLIANCE_ID % gms['_id'] + "/decommission", {"decommissioned":True})
        except Exception as e:
            logger.error(e)
