import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import lab_credentials


pytestmark = [
    pytest.mark.systemtest_vxoa_aaa,
    pytest.mark.administration_user_management,
    pytest.mark.test_verify_aaa_login_to_appliance_with_first_auth_order_local_and_multiple_radius_server_authentication
]
class TestVerifyAaaLoginToApplicanceWithFirstAuthOrderLocalMultipleRadiusServerAuthentication(SystemVxoaUserAuthAAATemp, TestCase):
    """
    VXOA-54223:
    Verification of authentication order when Radius Server is configured as first option, second option with "local" and third option as "none"
    author: lyang
    """

    def init(self):
        self.server_auth_types = ['radius']
        self.authentication_order = ['local', 'radius']
        self.server_configuration = {
            "radius":
                [
                    {"host": self.tga_mgmt_addr, "auth_port": 1812, "key": lab_credentials.get('lab_password'), "timeout": 3,
                     "retransmit": 1},
                    {"host": self.tgb_mgmt_addr, "auth_port": 1812, "key": lab_credentials.get('lab_password'), "timeout": 3,
                     "retransmit": 1},
                    {"host": self.wanem_mgmt_addr, "auth_port": 1812, "key": lab_credentials.get('lab_password'), "timeout": 3,
                     "retransmit": 1}
                ],
            "tacacs": []
        }

    def test_verify_aaa_login_to_appliance_with_first_auth_order_local_and_multiple_radius_server_authentication(self):
        self.systemVxoaUserAuthAAATemp()
        self.postAuthenticationByRest()
        self.step.genStep("Stop all radius servers")
        self.wanemsession.execute("systemctl stop radiusd")
        self.tgb.execute("systemctl stop radiusd")
        self.tga.execute("systemctl stop radiusd")

        self.step.genStep("Login to the appliance with user credentials (which is available on local database)")
        result = self.sshLogin(src_tg=self.tga, dest_sp=self.spa_lan0,
                               username=self.default_login, password=self.default_password)
        self.step.genInfo("Expect result is True, actual it is %s" % result)
        assert_true(result)

        self.step.genStep("Start all radius servers")
        self.wanemsession.execute("systemctl Start radiusd")
        self.tgb.execute("systemctl Start radiusd")
        self.tga.execute("systemctl Start radiusd")

        self.step.genStep(
            "From TGA perform ssh to LAN0 of the SPA appliance with  username:userradwanem on the last available server")
        result = self.sshLogin(src_tg=self.tga, dest_sp=self.spa_lan0,
                               username='userradwanem', password=lab_credentials.get('lab_password'))
        self.step.genInfo("Expect result is False, actual it is %s" % result)
        assert_false(result)

        self.step.genStep("From TGA perform ssh to LAN0 of the SPA appliance with incorrect username:invaliduser")
        result = self.sshLogin(src_tg=self.tga, dest_sp=self.spa_lan0,
                               username='invaliduser', password=lab_credentials.get('lab_password'))
        self.step.genInfo("Expect result is False, actual it is %s" % result)
        assert_false(result)

        self.step.genStep("Stop all radius servers")
        self.wanemsession.execute("systemctl stop radiusd")
        self.tgb.execute("systemctl stop radiusd")
        self.tga.execute("systemctl stop radiusd")


