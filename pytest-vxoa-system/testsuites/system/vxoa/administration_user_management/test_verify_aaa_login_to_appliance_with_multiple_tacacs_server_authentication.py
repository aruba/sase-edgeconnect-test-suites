import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import lab_credentials


pytestmark = [
    pytest.mark.systemtest_vxoa_aaa,
    pytest.mark.systemtest_vxoa_aaa_mini,
    pytest.mark.administration_user_management,
    pytest.mark.test_verify_aaa_login_to_appliance_with_multiple_tacacs_server_authentication
]
class TestVerifyAaaLoginToApplicanceWithMultipleTacacsServerAuthentication(SystemVxoaUserAuthAAATemp, TestCase):
    """
    VXOA-54225:
    Verification of authentication order when TACACS+ Server is configured as first option, second option with "local" and third option as "none"
    author: lyang
    """

    def init(self):
        self.server_auth_types = ['tacacs']
        self.authentication_order = ['tacacs+', 'local']
        self.server_configuration = {
            "radius": [],
            "tacacs":
                [
                    {"host": "%s" % self.tga_mgmt_addr, "auth_port": 49, "auth_type": 'pap', "key": lab_credentials.get('lab_password'),
                     "timeout": 3, "retransmit": 1},
                    {"host": self.tgb_mgmt_addr, "auth_port": 49, "auth_type": 'pap', "key": lab_credentials.get('lab_password'),
                     "timeout": 3, "retransmit": 1},
                    {"host": self.wanem_mgmt_addr, "auth_port": 49, "auth_type": 'pap', "key": lab_credentials.get('lab_password'),
                     "timeout": 3, "retransmit": 1}
                ]
        }

    def test_verify_aaa_login_to_appliance_with_multiple_tacacs_server_authentication(self):
        self.systemVxoaUserAuthAAATemp()
        self.postAuthenticationByRest()
        self.step.genStep("Stop all tacacs servers")
        self.wanemsession.execute("service tac_plus stop")
        self.tgb.execute("service tac_plus stop")
        self.tga.execute("service tac_plus stop")

        self.step.genStep("Login to the appliance with user credentials (which is available on local database)")
        result = self.sshLogin(src_tg=self.tga, dest_sp=self.spa_lan0,
                               username=self.default_login, password=self.default_password)
        self.step.genInfo("Expect result is True, actual it is %s" % result)
        assert_true(result)
        self.step.genStep("Start all tacacs servers")
        self.wanemsession.execute("service tac_plus start")
        self.tgb.execute("service tac_plus start")
        self.tga.execute("service tac_plus start")
        self.step.genStep(
            "From TGA perform ssh to LAN0 of the SPA appliance with  username:userradwanem on the last available server")
        result = self.sshLogin(src_tg=self.tga, dest_sp=self.spa_lan0,
                               username='userradwanem', password=lab_credentials.get('lab_password'))
        self.step.genInfo("Expect result is False, actual it is %s" % result)
        assert_false(result)

        self.step.genStep("From TGA perform ssh to LAN0 of the SPA appliance with incorrect username:invaliduser")
        result = self.sshLogin(src_tg=self.tga, dest_sp=self.spa_lan0,
                               username='invaliduser', password="incorrect")
        self.step.genInfo("Expect result is False, actual it is %s" % result)
        assert_false(result)
        self.step.genStep("Stop all tacacs servers")
        self.wanemsession.execute("service tac_plus stop")
        self.tgb.execute("service tac_plus stop")
        self.tga.execute("service tac_plus stop")




