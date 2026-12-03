import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_aaa,
    pytest.mark.systemtest_vxoa_aaa_mini,
    pytest.mark.administration_user_management,
    pytest.mark.test_verification_of_authorization_default_user_and_user_authenticated_by_local_server
]
class TestVerificationOfAuthorizationDefaultUserAndUserAuthenticatedByLocalServer(SystemVxoaUserAuthAAATemp, TestCase):
    """
    VXOA-53999:
    Verification of Authorization Map Order set to "Local Only" and user authenticated by local server
    author: lyang
    """

    def init(self):
        # ['remote-first', 'local-only', 'remote-only']
        self.map_order = self.authorization_map_order[1]
        self.test_user = self.drive_data['test_user'][0]
        self.test_user_password = self.drive_data['test_user'][1]

    def addUserByCli(self, username, password):
        cmd = "username %s password %s" % (username, password)
        self.spsessions[0].execute(cmd)
        self.spsessions[0].execute("wr m")
        time.sleep(3)

    def test_verification_of_authorization_default_user_and_user_authenticated_by_local_server(self):
        self.systemVxoaUserAuthAAATemp()
        self.addUserByCli(username=self.test_user, password=self.test_user_password)
        self.wanemsession.execute("service tac_plus stop")
        self.wanemsession.execute("systemctl stop radiusd")
        self.tgb.execute("service tac_plus stop")
        self.tgb.execute("systemctl stop radiusd")
        self.server_auth_types = ['tacacs']
        self.authentication_order = ['tacacs+', 'local']
        self.host = self.wanem1_eth1
        self.auth_port = 49
        self.auth_type = 'pap'
        self.orig_key = 'SP@123'
        self.timeout = 3
        self.retransmit = 1
        self.step.genStep("Set tacacs+ server default keys")
        self.server_configuration = {
            "radius": [],
            "tacacs":
                [
                    {"host": "%s" % self.wanem1_eth1, "auth_port": self.auth_port, "auth_type": self.auth_type,
                     "key": self.orig_key, "timeout": self.timeout, "retransmit": self.retransmit},
                    {"host": "%s" % self.tgb_eth1, "auth_port": self.auth_port, "auth_type": self.auth_type,
                     "key": self.orig_key, "timeout": self.timeout, "retransmit": self.retransmit}
                ]
        }
        self.postAuthenticationByRest()
        self.step.genStep("Login to appliance with user credentials admin (which has privilege admin)")
        result = self.sshLogin(src_tg=self.tga, dest_sp=self.spa_lan0,
                               username=self.default_login, password=self.default_password)
        self.step.genInfo("Expect result is True, actual it is %s" % result)
        assert_true(result)


        self.step.genStep("Login to appliance with user credentials useradm (which has privilege admin)")
        result = self.sshLogin(src_tg=self.tga, dest_sp=self.spa_lan0,
                               username=self.test_user, password=self.test_user_password)
        self.step.genInfo("Expect result is True, actual it is %s" % result)
        assert_true(result)

        self.restoreAuthenticationByRest()
        self.server_auth_types = ['radius']
        self.authentication_order = ['radius', 'local']
        self.test_server = self.wanemsession
        self.orig_key = 'testing123'
        self.server_configuration = {
            "radius": [
                {"host": self.wanem1_eth1, "auth_port": 1812, "key": self.orig_key, "timeout": 3, "retransmit": 1},
                {"host": self.tgb_eth1, "auth_port": 1812, "key": self.orig_key, "timeout": 3, "retransmit": 1}
            ],
            "tacacs":
                []
        }
        self.postAuthenticationByRest()
        self.step.genStep("Login to appliance with user credentials admin (which has privilege admin)")
        result = self.sshLogin(src_tg=self.tga, dest_sp=self.spa_lan0,
                               username=self.default_login, password=self.default_password)
        self.step.genInfo("Expect result is True, actual it is %s" % result)
        assert_true(result)

        self.step.genStep("Login to appliance with user credentials useradm (which has privilege admin)")
        result = self.sshLogin(src_tg=self.tga, dest_sp=self.spa_lan0,
                               username=self.test_user, password=self.test_user_password)
        self.step.genInfo("Expect result is True, actual it is %s" % result)
        assert_true(result)

    def tear_down(self):
        cmd = "no username %s" % self.test_user
        self.spsessions[0].execute(cmd)
        self.spsessions[0].execute("wr m")
        time.sleep(3)

