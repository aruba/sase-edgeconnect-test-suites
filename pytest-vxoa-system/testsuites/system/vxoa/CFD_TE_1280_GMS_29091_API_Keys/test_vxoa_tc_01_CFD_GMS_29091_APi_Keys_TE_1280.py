import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.ipf_zbf_interop_TE_1250,
    pytest.mark.CFD_GMS_29091_APi_Keys_TE_1280,
    pytest.mark.test_vxoa_tc_01_CFD_GMS_29091_APi_Keys_TE_1280
]
class testVxoaTc01CfdGMS29091ApiKeysTE1280(TestCase):
    """
    TE-1250:    Automation Task for GMS-29091: API Keys: Orchestrator REST API with API return error 403
    CFD JIRA:   GMS-29091 : Orchestrator REST API with API return error 403
    author:     Pavan

    Topology:
                                                     _______________________
                                                    |SQA-AUTO4_ORCHESTRATOR|
                                                    -----------------------
                                                              |
                SQA-AUTO4-wanem-----------------------SQA-AUTO4-ECVA/ECVB------------------------ SQA-AUTO4-TG

    Testcase:   Orchestrator REST API with API return error 403

    Test steps:
                1. Configure API key in Orchestrator with the following configuration.
                2. We’ll get a key after creating API key. Copy it.
                3. From Wanem/ TG, Use below command to perform an HTTP GET request to all the API endpoints by changing nePK id.
                4. Paste the api key copied from above in below command and replace X.X.X.X with Orch IP.
                    curl -v --insecure -XGET 'https://X.X.X.X/gms/rest/appliance?nePk=0.NE&apiKey=COPY_FROM_ORCH_API_KEYS'
                5. We notice with some endpoints, getting HTTP error 403 and for remaining getting HTTP 200.


    Supported VXOA version: NA
    Feature:                API Keys
    Keyword:                API Keys
    Category/Group:         CFD_GMS_29091_APi_Keys_TE_1280, ipf_zbf_interop_TE_1250
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")

        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.components = ApMgmGlobals.getTestbed().testbed['components']
        self.gms_ip = self.components[self.tb_params['PORTAL_ACCOUNT'] + "-ORCHESTRATOR"]['mgmt_addr']

        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.a_ne = [x for x in appliances if x['hostName'].endswith('A')][0]['id']
        self.b_ne = [x for x in appliances if x['hostName'].endswith('B')][0]['id']

        self.wanems = unittest_globals.UnitTestGlobals.getTestbed().WEs()
        ssh_private_key = None
        self.wanem_session = session.Wan_Emulator(self.wanems[0], ssh_private_key=ssh_private_key)

        self.tgs_name = [self.tb_params['PORTAL_ACCOUNT'] + '-TGB2']
        if self.tgs_name: self.tgs = createSpecificTgInfos(self.tgs_name, 'full')

        self.api_key_config = {
            "active": True,
            "description": self.drive_data['api_name'][1],
            "expiration": 0,
            "ipList": [],
            "name": self.drive_data['api_name'][0],
            "permission": "net_read",
            "rbacRoles": "SiteAdmin,SiteUpgradeAdmin,Monitor,SiteMonitor,Support,OverlayAdmin,SiteOperator,OrchestratorAdmin,ConfigAdmin,SuperAdmin",
            "applianceAccessGroup": ""
        }
        self.error_msg_string = "< HTTP/1.1 403 Forbidden"
        self.success_msg_string = "< HTTP/1.1 200 OK"

    def test_vxoa_tc_01_CFD_GMS_29091_APi_Keys_TE_1280(self):

        self.createNewAPIKey(self.api_key_config)
        time.sleep(30)
        self.result_api_key = self.getAPIKey(self.drive_data['api_name'][0])
        self.key = self.result_api_key[0]["key"]

        time.sleep(30)

        self.step.genInfo("Try to get API from TGB2 using CURL")
        for i in range(3):
            result_1 = self.tgs[0]['tgsess'].execute("curl -v --insecure -XGET 'https://"+self.gms_ip+"/gms/rest/appliance?nePk="+self.a_ne+"&apiKey="+self.key+"'")
            result_2 = self.tgs[0]['tgsess'].execute("curl -v --insecure -XGET 'https://"+self.gms_ip+"/gms/rest/appliance?nePk="+self.a_ne+"&apiKey="+self.key+"'")

        self.step.genInfo("Try to get API from Wanem Using CURL")

        result_3 = self.wanem_session.execute("curl -v --insecure -XGET 'https://"+self.gms_ip+"/gms/rest/appliance?nePk="+self.a_ne+"&apiKey="+self.key+"'")
        result_4 = self.wanem_session.execute("curl -v --insecure -XGET 'https://"+self.gms_ip+"/gms/rest/appliance?nePk="+self.b_ne+"&apiKey="+self.key+"'")

        for res in [result_1,result_2,result_3,result_4]:
            i = 1
            if self.error_msg_string in res:
                self.step.genInfo(" CURL API get command for result_%s is \n\n\n ------%s \n\n\n ------ Error Msg : %s is observed You have hit CFD GMS 29091"
                                  %(i , res, self.error_msg_string))
                assert_false(self.error_msg_string in res)
            else:
                self.step.genInfo(" CURL API get command for result_%s is \n\n\n ------%s \n\n\n ------ Error Msg - %s is NOT seen || CFD MS 29091 is FIXED "
                                  % (i ,res, self.error_msg_string))
                assert_true(self.success_msg_string in res)
            i = i + 1

    def createNewAPIKey(self,config):
        self.step.genStep("Create API keys on the GMS ")
        postGmsRestSession(GmsRestURL.API_KEY ,config)
        self.step.genStep("Created API keys on the GMS ")
        time.sleep(20)

    def deleteAPIKey(self, name):
        self.step.genStep("Delete API keys on the GMS ")
        deleteGmsRestSession(GmsRestURL.API_KEYS %name)
        self.step.genStep("Deleted API keys on the GMS ")
        time.sleep(20)

    def getAPIKey(self, name):
        self.step.genStep("Get API keys on the GMS ")
        return getGmsRestSession(GmsRestURL.API_KEYS % name)

    def tearDown(self):
        self.step.genStep("Testcase TearDown")
        self.deleteAPIKey(self.drive_data['api_name'][0])