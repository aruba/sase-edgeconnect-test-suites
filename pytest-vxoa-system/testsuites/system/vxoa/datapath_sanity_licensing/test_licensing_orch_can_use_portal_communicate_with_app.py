import pytest
from api.common.apmgm_dependency import *


pytestmark = [
    pytest.mark.datapath_sanity,
    pytest.mark.datapath_sanity_licensing,
    pytest.mark.test_licensing_orch_can_use_portal_communicate_with_app,
    pytest.mark.skip()
]
class LicensingOrchCanUsePortalCommunicateWithApp(TestCase):
    """
    vxoa-3565:Licensing - Validate orchestrator can use portal as proxy to communicate with appliance
    author: xkong
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.portal_port = self.drive_data['portal_host'][0]
        self.portalrest = PortalRest()
        self.gmsrest = GmsRest()
        self.gms_host = GmsTestGlobals.getGMSHost()
        self.gms_ip = self.gms_host['mgmt_addr']
        self.gms_name = self.gms_host['name']
        self.testbed = GmsTestGlobals.getTestbed().testbed
        self.portal_host = self.testbed['parameters']['PORTAL_HOST'] #portal.example.com
        self.portal_ip = self.__getIPbyDomainName(sess=self.spsessions[0], domain_name=self.portal_host)
        self.regist_account = self.testbed['parameters']['PORTAL_ACCOUNT']
        self.regist_key = self.testbed['parameters']['PORTAL_ACCOUNT_KEY']
        self.regist_group = "Unassigned"
        self.regist_site = "Unassigned"
        self.gms_sess = None

    def __getIPbyDomainName(self, sess, domain_name=""):
        ipPattern = re.compile('\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}')
        if re.match(ipPattern, domain_name):
            return domain_name
        else:
            output = sess.execute("ping %s -c 3" % domain_name)
            ret = re.findall(ipPattern, output)
            if len(ret) > 0:
                return ret[0]
            else:
                return domain_name

    def test_LicensingOrchCanUsePortalCommunicateWithApp(self):
        self.step.genStep("Clear the records of account by portal API")
        self.portalrest.decommissionAll(self.regist_account)

        self.step.genStep("Delete the appliance A from the orchestrator")
        app_data = getGmsRestSession(GmsRestURL.APPLIANCE)
        for app in app_data:
            if app['ip'] == self.sps[0]["mgmt_addr"]:
                deleteGmsRestSession(GmsRestURL.APPLIANCE_NEPK % app['nePk'])

        self.__gmsOperation()

        self.__verifyAppOrGmsInPortal(self.gms_name, isGms=True)

        self.__applianceOperationConfig(self.portal_ip)

        self.__applianceOperationRegist()

        self.__verifyAppOrGmsInPortal(self.sps[0]["name"])

        self.__verifyApplianceDiscovered()

    def __verifyApplianceDiscovered(self):
        self.step.genStep('Verify appliance is discovered in orchestrator')
        hostnames = []
        app_discovered = getGmsRestSession(GmsRestURL.APPLIANCE_DISCOVERED)
        for appliance in app_discovered:
            host_name = (appliance['applianceInfo']['hostname']).encode('raw_unicode_escape')
            hostnames.append(host_name)
        #Sometimes the appliance is in denied list
        app_denied = getGmsRestSession(GmsRestURL.APPLIANCE_DENIED)
        for appliance in app_denied:
           host_name = (appliance['applianceInfo']['hostname']).encode('raw_unicode_escape')
           hostnames.append(host_name)
        assert_true((self.sps[0]["name"] in hostnames) or (self.sps[0]["name"].upper() in hostnames))


    def __verifyAppOrGmsInPortal(self, name, isGms = False):
        self.step.genStep('Verify %s has been registered in portal' % (name))
        if isGms:
            active_appliances = self.__getActiveGMS(self.regist_account)
        else:
            active_appliances = self.portalrest.activeAppliances(self.regist_account)
        hostnames = []
        for appliance in active_appliances:
            assert_equal(appliance['accountName'], self.regist_account)
            host_name = (appliance['registration']['hostname']).encode('raw_unicode_escape')
            self.step.genInfo('Host name : %s' % (host_name))
            hostnames.append(host_name.upper())
        assert_true((name in hostnames) or (name.upper() in hostnames))

    def __applianceOperationRegist(self):
        # Input valid license key, portal account/account key in License & Registration page of appliance
        self.step.genStep("Register account with valid license key, portal account and account key by appliance API")
        json_data = {}
        json_data['accountKey'] = self.regist_key
        json_data['account'] = self.regist_account
        json_data['group'] = self.regist_group
        json_data['site'] = self.regist_site
        resp = appliancePost(RestURL.SPPORTAL_REGISTER, json_data)

        assert_true(self.__checkRegisteredStatus())

    def __applianceOperationConfig(self, primaryIp):
        # Input orchestrator ip as host and right port in Ecorg Cloud Portal page of appliance
        self.step.genStep("Configure Portal with portal ip as host and right port in appliance A")
        self.step.genInfo("Host : %s" % (self.portal_ip))
        # "primaryIp": "<redacted-ip>","primaryPort": 443,"helpEnabled": false
        json_data = {}
        json_data['primaryIp'] = primaryIp
        json_data['primaryPort'] = '443'
        json_data['helpEnabled'] = 'false'
        resp = appliancePost(RestURL.SPPORTAL_CONFIG, json_data)

        #tearDown needn't to verify
        if self.portal_host != primaryIp:
            assert_true(self.__checkConnectivityStatus(primaryIp))

    def __gmsOperation(self):
        # Input right portal ip or domain name and port in Orchestrator
        self.__configPortalInGms()

        postGmsRestSession(GmsRestURL.SPPORTAL_REGISTRATION, {})
        self.step.genStep("Waiting for 30 seconds")
        time.sleep(30)

        self.step.genStep("Verify the connectivity status of portal by gms API")
        # portal connectivity status. 0: Unable to connect 1: Connected 2: Connecting
        connectPortalStatus = getGmsRestSession(GmsRestURL.SPPORTAL_CONNECTIVITY)
        assert_equal(connectPortalStatus['portal'], 1)

        assert_true(self.__approvedGmsInPortal())

    def __configPortalInGms(self):
        self.step.genStep("Configure account with right portal ip or domain name and port by gms API")
        self.step.genInfo('Account: {0}; Group: {1}; Key: {2}; Site: {3}; Portal host: {4}; Portal port: {5}'.format(self.regist_account, self.regist_group, self.regist_key, self.regist_site, self.portal_ip, self.portal_port))
        def_data = {"registration": {"account": self.regist_account, "group": self.regist_group, "key": self.regist_key,
                                     "site": self.regist_site}, "host": self.portal_ip, "port": self.portal_port}
        postGmsRestSession(GmsRestURL.SPPORTAL_CONFIG, def_data)
        postGmsRestSession(GmsRestURL.SPPORTAL_START_REGISTER_UUID_SERVICE,{})

    def __checkRegisteredStatus(self):
        for i in range(15):
            self.step.genStep('Loop [%s]----Verify registered status is changed to OK' % (i))
            json_data = applianceGet(RestURL.SPPORTAL_REGISTER)
            if json_data['registered']:
                return True
            self.step.genInfo('Wait for 20 seconds.')
            time.sleep(20)
        return False

    def __checkConnectivityStatus(self, primaryIp):
        for i in range(30):
            self.step.genStep('Loop [%s]----Verify portal host connectivity' % (i))
            json_data = applianceGet(RestURL.SPPORTAL_CONNECTIVITY)
            self.step.genInfo('connectionStatus :%s and lastPortalIp :%s' % (json_data['portalExt']['connectionStatus'], json_data['portalExt']['lastPortalIp']))
            if json_data['portalExt']['connectionStatus'] == 1 and json_data['portalExt']['lastPortalIp'] == primaryIp:
                return True
            self.step.genInfo('Wait for 15 seconds.')
            time.sleep(15)
        return False

    def __restoreGms(self):
        self.gms_sess = self.__createGmsCliSession()
        currentvVrsion = self.__getCurrentVersion()

        self.step.genStep('Upgade GMS to %s restore original setup' % (currentvVrsion))
        testR = self.gms_sess.execute('dailyupdate.sh -v %s' % (currentvVrsion[:3]))
        assert_true(self.__getStatus(currentvVrsion))

        self.gms_sess.close()

    def __createGmsCliSession(self):
        ''' creates persistent cli session to gms for the entire duration of the tests
        '''
        self.gms_host['login'] = 'root'
        self.gms_host['password'] = '<set-gms-root-password>'

        ret = None
        attempt = 0
        while True:
            try:
                loggedin = False
                ret = session.Gms_Shell(self.gms_host, sys.stdout)
                loggedin = True
                ret.execute("cd /root")
                break
            except:
                # retry after 10 seconds
                time.sleep(10)
            finally:
                attempt = attempt + 1
                if attempt > 10 and loggedin == False:
                    spassert(False, "Unable to log in to the gms server")

        return ret

    def __getStatus(self, version):
        for i in range(10):
            self.step.genInfo("==============Try %s===============" % int(i+1))
            self.step.genInfo("Wait for 30 seconds.")
            time.sleep(30)
            response = self.gms_sess.execute("/home/gms/gms/gmsadmin status")
            self.step.genInfo(response)
            act_version = self.__getCurrentVersion()
            if version in act_version:
                if "6.2" in version or "7.1" in version:
                    if "Standalone Server uptime" in response:
                        return True
                else:
                    if "GMS Server is up and servicing requests." in response:
                        return True
        return False

    def __getCurrentVersion(self):
        """
        Get current gms version.
        """
        response = self.gms_sess.execute("/home/gms/gms/gmsadmin status")
        version = re.findall(r'Release\s*([\.0-9]*)', response)[0]
        return version

    def __approvedGmsInPortal(self):
        for i in range(15):
            self.step.genStep('Loop [%s]----Verify the gms is active in portal' % (i))
            active_gms = self.__getActiveGMS(self.regist_account)
            if len(active_gms) > 0:
                self.step.genStep("Approve the orchestrator by portal API")
                postPortalRestSession(PortalRestURL.APPLIANCE_ID % active_gms[0]['_id'] + "/decommission", {"decommissioned":False})
                return True
            self.step.genInfo('Wait for 20 seconds.')
            time.sleep(20)
        return False

    def __getActiveGMS(self, account):
        acc = getPortalRestSession(PortalRestURL.ACCOUNT)
        acc_id = [x for x in acc if x['name'] == account][0]['_id']
        appliances = getPortalRestSession(PortalRestURL.APPLIANCE_ACCOUNT % acc_id)
        active_appliances = [x for x in appliances if not x['decommissioned'] and x['isGms']]
        return  active_appliances


    def tearDown(self):
        try:
            self.step.genStep("Restore portal host by appliance API")
            self.__applianceOperationConfig(self.portal_host)
            self.__restoreGms()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
