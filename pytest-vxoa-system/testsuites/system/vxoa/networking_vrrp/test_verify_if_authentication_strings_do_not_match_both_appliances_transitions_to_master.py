import pytest
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.system_vxoa_vrrp,
    pytest.mark.networking_vrrp,
    pytest.mark.test_verify_if_authentication_strings_do_not_match_both_appliances_transitions_to_master
]
class test_verify_if_authentication_strings_do_not_match_both_appliances_transitions_to_master(SystemVxoaVRRPTemp_2,TestCase):
    """
    vrrp 27
    Verify that if the Authentication strings do not match, both the appliances transitions to Master
    author: wwei
    """


    def test_verify_if_authentication_strings_do_not_match_both_appliances_transitions_to_master(self):

        self.step.genStep("Configure vrrp on ecvb,ecvc,Authentication String: %s and %s " % (lab_credentials.get('vrrp_auth'), lab_credentials.get('vrrp_auth_alt')))

        self.config_vrrp('130', self.vrrp_ip, self.sps[1],advtimer=1,auth=lab_credentials.get('vrrp_auth'))
        self.config_vrrp('130', self.vrrp_ip, self.sps[2],advtimer=1,auth=lab_credentials.get('vrrp_auth_alt'))
        time.sleep(60)

        self.step.genStep("The mode of VRRP configured at the beginning on ecvb,ecvc")
        content_ecvb=applianceGetBySp(RestURL.VRRP,sp=self.sps[1])[0]
        content_ecvc=applianceGetBySp(RestURL.VRRP,sp=self.sps[2])[0]
        mode_ecvb=content_ecvb['mode']
        mode_ecvc=content_ecvc['mode']
        assert_equal(mode_ecvb,'master')
        assert_equal(mode_ecvc,'master')


    def tearDown(self):
        try:
            self.step.genStep("delete vrrp on ecvb,ecvc")
            appliancePostBySp(RestURL.VRRP,data=[], sp=self.sps[1])
            appliancePostBySp(RestURL.VRRP,data=[], sp=self.sps[2])

            clearAllTgInfos(self.tgs)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)


