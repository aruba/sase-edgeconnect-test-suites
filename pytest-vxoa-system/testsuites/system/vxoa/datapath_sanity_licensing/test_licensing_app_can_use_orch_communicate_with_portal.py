import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.datapath_sanity,
    pytest.mark.datapath_sanity_licensing,
    pytest.mark.test_licensing_app_can_use_orch_communicate_with_portal,
    pytest.mark.skip()
]
class LicensingAPPCanUseOrchCommunicateWithPortal(TestCase):
    """
    vxoa-3564:Licensing - Validate appliance can use orchestrator as proxy to communicate with portal
    author: xkong
    Disabled the testcase due to VXOA-71331 - It's work as design
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.portal_port = self.drive_data['portal_host'][0]
        self.portalrest = PortalRest()
        self.gms_host = GmsTestGlobals.getGMSHost()
        self.gms_ip = self.gms_host['mgmt_addr']
        self.gms_name = self.gms_host['name']
        self.testbed = GmsTestGlobals.getTestbed().testbed
        self.portal_host = self.testbed['parameters']['PORTAL_HOST'] #portal.example.com
        self.regist_account = self.testbed['parameters']['PORTAL_ACCOUNT']
        self.regist_key = self.testbed['parameters']['PORTAL_ACCOUNT_KEY']
        self.regist_group = "Unassigned"
        self.regist_site = "Unassigned"

    def test_LicensingAPPCanUseOrchCommunicateWithPortal(self):
        self.step.genStep("Clear the records of account by portal API")
        self.portalrest.decommissionAll(self.regist_account)

        self.__gmsOperation()

        self.step.genStep("Configure Portal with orchestrator ip as host and right port by appliance API")
        self.__applianceOperationConfig(self.gms_ip)

        self.__applianceOperationRegist()

        self.step.genStep('Check the appliance %s has been registered by portal API' % (self.sps[0]["name"]))
        active_appliances = self.portalrest.activeAppliances(self.regist_account)
        hostnames = []
        for appliance in active_appliances:
            assert_equal(appliance['accountName'], self.regist_account)
            host_name = appliance['registration']['hostname']
            self.step.genInfo('Host name : %s' % (host_name))
            hostnames.append(host_name)
        assert_true((self.sps[0]["name"].upper() in hostnames) or (self.sps[0]["name"] in hostnames))


    def __applianceOperationRegist(self):
        # Input valid license key, portal account/account key in License & Registration page of appliance
        self.step.genStep("Register account with valid license key, portal account and account key by appliance API")
        json_data = {}
        json_data['accountKey'] = self.regist_key
        json_data['account'] = self.regist_account
        json_data['group'] = self.regist_group
        json_data['site'] = self.regist_site
        self.step.genInfo('Configuration infos: %s' % json_data)
        resp = appliancePost(RestURL.SPPORTAL_REGISTER, json_data)

        assert_true(self.__checkRegisteredStatus())

    def __applianceOperationConfig(self, primaryIp):
        # Input orchestrator ip as host and right port in Ecorg Cloud Portal page of appliance
        self.step.genInfo("Host : %s" % (primaryIp))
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
        time.sleep(60)

        self.step.genStep("Verify the connectivity status of portal by gms API")
        # portal connectivity status. 0: Unable to connect 1: Connected 2: Connecting
        connectPortalStatus = getGmsRestSession(GmsRestURL.SPPORTAL_CONNECTIVITY)
        self.step.genInfo('Actual portal connectivity status: %s' % connectPortalStatus['portal'])
        assert_equal(connectPortalStatus['portal'], 1)

        assert_true(self.__approvedGmsInPortal())

    def __configPortalInGms(self):
        self.step.genStep("Configure account with right portal ip or domain name and port by gms API")
        self.step.genInfo('Account: {0}; Group: {1}; Key: {2}; Site: {3}; Portal host: {4}; Portal port: {5}'.format(self.regist_account, self.regist_group, self.regist_key, self.regist_site, self.portal_host, self.portal_port))
        def_data = {"registration": {"account": self.regist_account, "group": self.regist_group, "key": self.regist_key,
                                     "site": self.regist_site}, "host": self.portal_host, "port": self.portal_port}
        postGmsRestSession(GmsRestURL.SPPORTAL_CONFIG, def_data)
        postGmsRestSession(GmsRestURL.SPPORTAL_START_REGISTER_UUID_SERVICE,{})

    def __checkRegisteredStatus(self):
        flag = False
        for i in range(15):
            self.step.genStep('Loop [%s]----Verify registered status is changed to OK' % (i))
            json_data = applianceGet(RestURL.SPPORTAL_REGISTER)
            if json_data['registered']:
                flag = True
                break
            self.step.genInfo('Wait for 20 seconds.')
            time.sleep(20)
        return flag

    def __checkConnectivityStatus(self, primaryIp):
        flag = False
        for i in range(15):
            self.step.genStep('Loop [%s]----Verify portal host connectivity' % (i))
            json_data = applianceGet(RestURL.SPPORTAL_CONNECTIVITY)
            self.step.genInfo("orchestratorIp is %s,lastPortalIp is %s,connectionStatus is %s" % (primaryIp,json_data['portalExt']['lastPortalIp'],json_data['portalExt']['connectionStatus']))
            if json_data['portalExt']['lastPortalIp'] == primaryIp and json_data['portalExt']['connectionStatus'] ==1:
                flag = True
                break
            self.step.genInfo('Wait for 20 seconds.')
            time.sleep(20)
        return flag

    def __approvedGmsInPortal(self):
        flag = False
        for i in range(15):
            self.step.genStep('Loop [%s]----Verify the gms information has been actived in portal' % (i))
            active_gms = self.__getActiveGMS(self.regist_account)
            if len(active_gms) == 1:
                self.step.genStep("Approve the orchestrator by portal API")
                results = postPortalRestSession(PortalRestURL.APPLIANCE_ID % active_gms[0]['_id'] + "/decommission", {"decommissioned":False})
                flag = True
                break
            self.step.genInfo('Wait for 20 seconds.')
            time.sleep(20)
        return flag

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
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
