import pytest
import time
import clearpass_helper

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.nac_auth,
    pytest.mark.nac_dot1x_auth,
    pytest.mark.test_tc21_nac_dot1x_auth_identity_request
]
class TestTC21NACDot1xAuthIdentityRequest(SystemVxoaNACAuthTemp, TestCase):
    """
        VXOA-76806: Dot1x Profile: Verify the functionality of "Interval between Identity Requests" + Segmentation disabled


        author: rbaranwal
        Test Steps:
            1. Configure Dot1x Auth on appliance lan interface.
            2. Configure interval between identity requests and max requests
            3. Start ping traffic from tg
            4. Check for EAP packets in tcpdump for verification
            5. flap lan0 interface
            6. Start ping traffic from TG
            7. start wpa client on TG from before last identity request
            8. Verify that nac station is authenticated.

        Topology:

        Supported VXOA version: 9.5.4+
        Feature: NAC Authentication
        Keyword: NAC Authentication
        Category/Group: NAC Authentication
    """

    def init(self):
        pass

    def test_tc21_nac_dot1x_auth_identity_request(self):
        max_req = 2
        idrequest_period = 120
        keyword = "EAP packet"
        filename = "/tmp/tcpdump.log"
        #count_init = self.count_keyword_in_log_messages(self.sp1, "HELD state, authentication failed")
        self.configure_dot1x_auth(self.sp1, dot1x_prof="dot1x_prof")
        self.modify_dot1x_auth_profile(self.sp1, "dot1x_prof", max_req=max_req, idrequest_period=idrequest_period)
        # Do not start wpa supplicant on tg client, and start ping
        # so that appliance will request for identity request at identity requests interval
        #self.wpa_dot1x_auth_request(self.tg_client1, conf_fp="/etc/wpa_supplicant/wpa_supplicant_fail.conf")
        cmd = "nohup tcpdump -l -i lan0 -Q out ether proto 0x888e > %s &" % filename
        spsess = self.spsession[self.sp1['name']]
        applianceCliToShell(spsess)
        spsess.execute(cmd)
        applianceShellToCli(spsess)
        count_init = self.count_keyword_in_log_messages(self.sp1, keyword, file=filename)
        self.sendPingTraffic(self.tg_client1, self.remote_dst_ip)
        time.sleep(idrequest_period-20)
        for i in range(int(int(max_req) + 1)):
            count = self.count_keyword_in_log_messages(self.sp1, keyword, file=filename)
            if count_init == count:
                assert_true(False, "no new identity request seen for iteration %s" % str(i+1))
            count_init = count
            time.sleep(idrequest_period)

        time.sleep(idrequest_period)
        count_new = self.count_keyword_in_log_messages(self.sp1, keyword, file=filename)
        assert_true(count_new >= count, "More than expected identity request are seen")

        self.abortTCPdump(self.sp1)
        self.abortPingTraffic(self.tg_client1)
        self.clear_nac_stations(self.sp1, self.nac_interfaces[0])

        cmd = "nohup tcpdump -l -i lan0 -Q out ether proto 0x888e > %s &" % filename
        spsess = self.spsession[self.sp1['name']]
        applianceCliToShell(spsess)
        spsess.execute(cmd)
        applianceShellToCli(spsess)

        count_init = self.count_keyword_in_log_messages(self.sp1, keyword, file=filename)
        self.sendPingTraffic(self.tg_client1, self.remote_dst_ip)
        time.sleep(idrequest_period - 20)
        for i in range(int(max_req) - 1):
            count = self.count_keyword_in_log_messages(self.sp1, keyword, file=filename)
            if count_init == count:
                assert_true(False, "no new identity request seen for iteration %s" % i + 1)
            count_init = count
            time.sleep(idrequest_period)
        self.wpa_dot1x_auth_request(self.tg_client1)
        time.sleep(90)
        self.verify_nac_station_state(self.sp1, self.mac_addresses[0], pae_state="AUTHENTICATED",
                                      eap_state="SUCCESS2 (AUTHORIZED)",
                                      auth_type="802.1x")

        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Tx Action',
             'value': 'to_SQA-AUTO9-ECVC_Default'
             }
        ]
        assert_true(self.verifyFlowDetail(src_ip=self.tg_client1['datapath_ip'], dst_ip=self.remote_dst_ip,
                                          sp=self.sp1, port=0, multiple_details=True,
                                          expected_flow_details=expected_flow_details))

    def tearDown(self):
        self.abortTCPdump(self.sp1)
        self.abortPingTraffic(self.tg_client1)
        self.remove_nac_config(self.sp1)
        self.clear_nac_stations(self.sp1, self.nac_interfaces[0])

