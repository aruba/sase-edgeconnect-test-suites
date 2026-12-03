import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *


pytestmark = [
    pytest.mark.Test_Get_BGP3_VXOA_After_Testbed_Upgraded
]
class Test_Get_BGP3_VXOA_After_Testbed_Upgraded(TestCase):
    """
    Just a simple script to check VXOA version after SQA-BGP3 testbed upgraded.
    author: jhuang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        # ECV
        # ECV
        self.sp_names = [
            'sqabgp3-ecva',
            'sqabgp3-ecvb',
            'sqabgp3-ecvb2',
            'sqabgp3-ecvc',
            'sqabgp3-ecvd',
            'sqabgp3-ecve',
            'sqabgp3-ecvf'
        ]
        self.step.genInfo('self.sp_names: %s' % self.sp_names)
        self.sps = []
        for name in self.sp_names:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']

    def test_Get_BGP3_VXOA_After_Testbed_Upgraded(self):
        self.step.genStep("Just a simple script to check VXOA version after SQA-BGP3 testbed upgraded.")
        vxoa_ver = getApplianceVersion(self.spsessions[0], 'full')
        self.step.genInfo("VXOA version: %s" % vxoa_ver)

        self.beyond_821x = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0368')))
        self.step.genInfo('beyond_821x: %s' % self.beyond_821x)
        self.gmsrest = GmsRest()
        self.gms_ip = GmsTestGlobals.getGMSHost()['mgmt_addr']
        self.step.genInfo('self.gms_ip: %s' % self.gms_ip)

        self.step.genStep('Config appliances gms ip')
        for sp, name in enumerate(self.sp_names):
            self.step.genStep("Disable cert verification on appliances and Set Portal Account")
            cmd_ism = [
                '/cn/jsond/config/security/ssl_cert/verify_portal value bool false',
                '/cn/tunneld/portal/config/host value string %s' % self.tb_params['PORTAL_HOST'],
                '/cn/tunneld/portal/config/registration/account value string %s' % self.tb_params['PORTAL_ACCOUNT'],
                '/cn/tunneld/portal/config/registration/key value string %s' % self.tb_params['PORTAL_ACCOUNT_KEY']
            ]
            list(map(lambda x: self.spsessions[sp].execute('internal set modify - %s' % x), cmd_ism))
            time.sleep(5)

            self.step.genStep('Set Orchestrator ip address [%s] for appliance: %s' % (self.gms_ip, name))
            gms_json = {
                str(self.gms_ip): {
                    "self": str(self.gms_ip),
                    "ssl_enabled": True,
                    "keepalive_count": 1,
                    "port": 443
                }
            }
            ret = appliancePostBySp(RestURL.GMS_REACHABILITY, gms_json, self.sps[sp])
            self.step.genInfo(ret)

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')

            self.step.genStep('Close Appliances.')
            for sess in self.spsessions:
                sess.execute('wr m')
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)