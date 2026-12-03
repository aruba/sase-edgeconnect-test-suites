import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_CFD_Automation,
    pytest.mark.test_cfd_te_857_Internal_IP_Disclosure
]
class TE857InternalIPDisclosureGMS(unittest.TestCase):
    """
    TE-857: CFD automation
    Vulnerability Web Server HTTP Header Internal IP Disclosure
    author: Daneswari
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.tgsession = createSpecificTgInfos(['tga'])[0]['tgsess']

    def init(self):
        pass

    def test_cfd_te_857_Internal_IP_Disclosure(self):
        self.gms_host = GmsTestGlobals.getGMSHost()
        self.step.genInfo('Run curl --head https://gms_ip --insecure cmd on tg')
        res = self.tgsession.execute("curl --head https://"+ self.gms_host['mgmt_addr'] +" --insecure")
        self.step.genInfo('Res: ' +str(res))
        self.step.genInfo('Verify result')
        #HTTP/1.1 302 Found
        #Date: Wed, 19 Aug 2020 05:56:45 GMT
        #Location: https://<redacted-ip>/9.0.0.40604/     --> here we should not see orch IP (this is the issue) should display like: Location: /9.0.0.40604/
        #Content-Length: 0
        assert_true("HTTP/1.1 302 Found" in res)
        assert_false(self.gms_host['mgmt_addr'] in res)
        
    def tearDown(self):
        try:
            self.tgsession.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)


