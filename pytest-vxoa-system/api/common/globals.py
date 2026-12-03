import os
import re
import time

from selenium.webdriver.remote.webdriver import WebDriver as RemoteWebDriver
from selenium.webdriver.common.desired_capabilities import DesiredCapabilities
from selenium.webdriver.common.proxy import Proxy
from selenium.webdriver.common.proxy import ProxyType
from selenium.webdriver import ChromeOptions

from unittest_globals import UnitTestGlobals
import session
import gmsCliHelper

from loadcsvfile import ReadCSVConfigFile

class GmsTestGlobals(object):
    WEBDRIVER = None
    TESTBED = None
    GMSHOST = None
    GMSVERSION = None
    SELENIUMSERVER = None

    @classmethod
    def getTestbed(cls):
        if GmsTestGlobals.TESTBED == None:
            if not 'PYUNIT_TESTBED' in os.environ:
                os.environ['PYUNIT_TESTBED'] = ReadCSVConfigFile("config.csv")["Testbed_name"]
            GmsTestGlobals.TESTBED = UnitTestGlobals.getTestbed()

        return GmsTestGlobals.TESTBED

    @classmethod
    def getSelServer(cls):
        """
        This method is to get selenium server's information. You can define the
        environment variable as follows:
        $export GMS_SELENIUMSERVER=<redacted-ip>

        If no GMS_SELENIUMSERVER defined, will read Selenium_server info
        from config.csv

        return: {'mgmt_addr':ip, 'login':user, 'password':password}
        """
        if GmsTestGlobals.SELENIUMSERVER == None:
            if 'GMS_SELENIUMSERVER' in os.environ:
                GmsTestGlobals.SELENIUMSERVER = os.environ['GMS_SELENIUMSERVER']
            else:
                GmsTestGlobals.SELENIUMSERVER = ReadCSVConfigFile("config.csv")["Selenium_server"]

        return  {'mgmt_addr':GmsTestGlobals.SELENIUMSERVER, 'login':ReadCSVConfigFile("config.csv")["Selenium_user"], 'password':ReadCSVConfigFile("config.csv")["Selenium_passwd"]}

    @classmethod
    def getWebDriver(cls):
        """
        Create global webdriver.
        """
        selport = ":4444"
        if GmsTestGlobals.WEBDRIVER == None:
            seleserver = GmsTestGlobals.getSelServer()['mgmt_addr']
            if 'SELENIUM_BROWSER' in os.environ:
                browser = os.environ['SELENIUM_BROWSER']
            else:
                browser = ReadCSVConfigFile("config.csv")["Selenium_browser"]
            
            if browser == "CHROME":
                opts = ChromeOptions()
                opts.add_argument("--disable-popup-blocking")
                opts.add_argument("--ignore-certificate-errors")
                opts.add_argument("--incognito")
                opts.add_argument("-disable-gpu")
                opts.add_experimental_option("prefs",{'profile.default_content_setting_values.automatic_downloads':1})
                opts.add_experimental_option("w3c",False)
                capabilities = opts.to_capabilities()
            else:
                capabilities = eval("DesiredCapabilities." + browser)

            GmsTestGlobals.WEBDRIVER = RemoteWebDriver("http://" + seleserver + selport + "/wd/hub", capabilities)
            GmsTestGlobals.WEBDRIVER.implicitly_wait(30)
            GmsTestGlobals.WEBDRIVER.maximize_window()

        return GmsTestGlobals.WEBDRIVER

    @classmethod
    def getGMSHost(cls):
        if GmsTestGlobals.GMSHOST == None:
            if GmsTestGlobals.TESTBED == None:
                GmsTestGlobals.getTestbed()
            GmsTestGlobals.GMSHOST = UnitTestGlobals.getGmsHost()

        return GmsTestGlobals.GMSHOST

    @classmethod
    def getGMSVersion(cls, user=None, password=None, ssh_private_key=None):
        """
        Get GMS version.
        return: the string presents GMS version. Like "6.0.0.18919"
                The string will be used as part of URL for webdriver
        """
        if GmsTestGlobals.GMSVERSION == None:
            session = gmsCliHelper.createGmsCliSession(user=user, password=password, ssh_private_key=ssh_private_key)
            GmsTestGlobals.GMSVERSION = gmsCliHelper.getGmsVersion(session)
            gmsCliHelper.closeGmsCliSession(session)
        return GmsTestGlobals.GMSVERSION

    @classmethod
    def isGmsSrvRunning(cls):
        '''
        Check if gms service is running on GMS server
        Return: True/False
        '''
        gms = GmsTestGlobals.getGMSHost()
        cmd = "cd gms;/home/gms/gms/gmsadmin status"
        pattern = "GMS Server is up and servicing requests"

        gmssess = session.Gms_Shell(gms)

        for i in range(0, 6):
            UnitTestGlobals.getLogger().info(cmd)
            output = gmssess.execute(cmd)
            UnitTestGlobals.getLogger().info(output)
            if re.search(pattern, output, re.M):
                gmssess.close()
                return True
            time.sleep(5)
        gmssess.close()
        return False


class ApMgmGlobals(GmsTestGlobals):
    APPLIANCE = None
    OTHER_APPLIANCE = None
    APPLIANCEVERSION = None

    @classmethod
    def getAppliance(cls):
        """
        classmethod to get appliance node. You can define appliance as follows:
        export SELENIUM_APPLIANCE="{'mgmt_addr': '<redacted-ip>', 'init_script': '', 'name': 'sel-vx1000a', 'role': 'spcli', 'login': 'admin', 'password': '<redacted>', 'id': '526L'}"
        if SELENIUM_APPLIANCE is not defined, script will read config.csv file 
        for appliance info in testbed
        return: dict of appliance configurations
        """
        if ApMgmGlobals.APPLIANCE == None:
            if 'SELENIUM_APPLIANCE' in os.environ:
                spenv = os.environ['SELENIUM_APPLIANCE']
                ApMgmGlobals.APPLIANCE = eval(spenv)
            else:
                sps = GmsTestGlobals.getTestbed().SPs()
                sps.sort(key=lambda x: x.get('name'))
                ApMgmGlobals.APPLIANCE = sps[int(ReadCSVConfigFile("config.csv")["Selenium_appliance"])]
        return ApMgmGlobals.APPLIANCE
        
    @classmethod
    def getOtherAppliance(cls):
        """
        classmethod to get the other appliance node of test bed. You can define appliance as follows:
        export SELENIUM_OTHER_APPLIANCE="{'mgmt_addr': '<redacted-ip>', 'init_script': '', 'name': 'sel-vx1000a', 'role': 'spcli', 'login': 'admin', 'password': '<redacted>', 'id': '526L'}"
        if SELENIUM_OTHER_APPLIANCE is not defined, script will read config.csv file 
        for appliance info in testbed
        return: dict of appliance configurations
        """
        if ApMgmGlobals.OTHER_APPLIANCE == None:
            if 'SELENIUM_OTHER_APPLIANCE' in os.environ:
                spenv = os.environ['SELENIUM_OTHER_APPLIANCE']
                ApMgmGlobals.OTHER_APPLIANCE = eval(spenv)
            else:
                if int(ReadCSVConfigFile("config.csv")["Selenium_appliance"]) == 0:
                    other_appliance = 1
                else:
                    other_appliance = 0
                sps = GmsTestGlobals.getTestbed().SPs()
                sps.sort(key=lambda x: x.get('name'))
                ApMgmGlobals.OTHER_APPLIANCE = sps[other_appliance]
        return ApMgmGlobals.OTHER_APPLIANCE
    
    @classmethod
    def getApplianceByIndex(cls, index):
        """
        classmethod to get specific index appliance node of test bed.
        index: 'a'/'b'/'c'/'d'/...
        return: dict of appliance configurations
        """
        sps = GmsTestGlobals.getTestbed().SPs()
        sp = [x for x in sps if x['name'].lower().endswith(index.lower())][0]
        return sp
        
    @classmethod
    def getallAppliance(cls):
        """
        classmethod to get all appliances node of test bed.
        return: sorted dict of appliance configurations
        """
        sps = GmsTestGlobals.getTestbed().SPs()
        sps.sort(key=lambda x: x.get('name'))
        return sps

    @classmethod
    def getApVer(cls):
        """
        Get appliance version information
        return: string like <redacted-ip>_43865
        """
        if ApMgmGlobals.APPLIANCEVERSION == None:
            # print 'os.environ: %s' % os.environ
            # For synchronous jobs(like BGP_Phase2_DHRM) that only use one specific appliance of the testbed,
            # We should check the specific appliance(sqabgp3-ecve) NOT the testbed first appliance(sqabgp3-ecva).
            if 'PYUNIT_APPLIANCE' in os.environ:
                # print 'PYUNIT_APPLIANCE: %s' % os.environ['PYUNIT_APPLIANCE']
                spsess = session.Appliance(ApMgmGlobals.getApplianceByIndex(os.environ['PYUNIT_APPLIANCE']))
            else:
                # else still check the testbed first appliance
                spsess = session.Appliance(ApMgmGlobals.getAppliance())
            # run cli 'show version concise' will get 'VXOA <redacted-ip>_75488f'
            response = spsess.execute("show version concise", timeout=60)
            pattern = re.compile("\s+(\d+\.\d+\.\d+\.\d+_\w+p?)")
            vers = pattern.findall(response)
            # APPLIANCEVERSION will be '<redacted-ip>_75488f'
            ApMgmGlobals.APPLIANCEVERSION = vers[0]
            spsess.close()
        return ApMgmGlobals.APPLIANCEVERSION
