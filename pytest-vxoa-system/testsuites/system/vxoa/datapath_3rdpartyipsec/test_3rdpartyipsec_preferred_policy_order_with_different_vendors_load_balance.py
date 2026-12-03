import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import lab_credentials


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.datapath_3rdpartyipsec_mini,
    pytest.mark.test_3rdpartyipsec_preferred_policy_order_with_different_vendors_load_balance
]
class Test3rdPartyIpsecPreferredPolicyOrderWithDifferentVendorsLoadBalance(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-42540: Configure tunnels PA & Zscaler using same peer as "Internet"; In overlay use "Internet" service for traffic destine to Internet; verify Internet traffic load balanced between PA & Zscaler tunnels.
    VXOA-42541: Configure tunnels PA & Zscaler using same peer as "Internet"; In overlay use "Internet" service for traffic destine to Internet; verify Internet traffic load balanced between PA & Zscaler tunnels.  Admin down the PA tunnel; verify all traffic takes remaining zscaler tunnel.
    VXOA-42542: Configure tunnels PA & Zscaler using same peer as "Internet"; In overlay use "Internet" service for traffic destine to Internet; verify Internet traffic load balanced between PA & Zscaler tunnels.  Admin down the PA tunnel; verify all traffic takes remaining zscaler tunnel.  Now admin up PA tunnel and verify new flows are load balanced on both tunnels.
    VXOA-42543: Configure tunnels PA & Zscaler using same peer as "Internet"; In overlay use "Internet" service for traffic destine to Internet; verify Internet traffic load balanced between PA & Zscaler tunnels.  Admin down the PA & Zscaler tunnels; verify all traffic is dropped.
    Modification: Instead of PA and Zscaler, changed to Zscaler and Symantec as PaloAlto has license issue.
    author: yizhang
    """
    def init(self):
        self.ol = {"name":self.ol_name,
                   "match":{'interfaceLabel': '4'},
                   "wanPorts":{"primary":["2"],"backup":[],"multiCrossConnect":{}},
                   "internetPolicy":{"policyList":[self.service_id[0]]}}
        self.tunnel_symantec = 'symantec_tunnel'
        self.tunnel_zscaler = 'zscaler_tunnel'

    def restore(self):
        self.ol = None
        self.gms_rest.removeApplyOverlay()
        self.gms_rest.delOverlays()
        self.applyOverlay()
        self.pt_tunnel = [self.tunnel_symantec, self.tunnel_zscaler] # For deleting

    def adminDownTunnel(self, tunnel, down=True):
        opr = 'down' if down else 'up'
        self.step.genStep("Admin %s tunnel %s." % (opr, tunnel))
        self.spsessions[0].execute("interface tunnel %s admin %s" % (tunnel, opr))
        self.step.genInfo("Sleep 5 seconds.")
        time.sleep(5)

    def test_3rdpartyipsec_preferred_policy_order_with_different_vendors_load_balance(self):
        # Apply overlay with preferred policy order:
        # isp_primary
        self.gms_rest.removeApplyOverlay()
        self.gms_rest.delOverlays()
        self.applyOverlay()

        # Commenting paloalto as it has license issue, will use symantec as other tunnel in this testcase 
        """
        # Create Paloalto tunnel
        self.ike_preshared_key = lab_credentials.get('ipsec_psk')
        self.ike_auth = self.ike_auth_data[0]  # sha1
        self.ike_encryption = self.ike_encryption_data[0] #aes128
        self.ike_dh = self.ike_dh_data[1] #14
        self.ike_lifetime = self.ike_lifetime_data[1] #60
        self.ike_dpd_delay = self.ike_dpd_delay_data[0]  #300
        self.ike_dpd_retry = self.ike_dpd_retry_data[0]  #5
        self.ike_identifier_type = self.ike_identifier_type_data[1]  # address
        self.ike_identifier = self.public_ip[0]  # <redacted-ip>
        self.ike_mode = self.ike_mode_data[1]  # main
        self.ipsec_auth = self.ipsec_auth_data[0]  # sha1
        self.ipsec_encryption = self.ipsec_encryption_data[3] #aes128
        self.ipsec_pfs_enable = True
        self.ipsec_pfs = self.ipsec_pfs_data[0] #14
        self.ipsec_replay = self.ipsec_replay_data[0] #1024
        self.ipsec_lifetime = self.ipsec_lifetime_data[1]  # 60
        self.ipsec_lifebytes = self.ipsec_lifebytes_data[1]  # 50
        self.remote_ip = self.drive_data['paloalto_remote_ip']
        self.ike_identifier_remote = self.remote_ip
        self.service = [self.drive_data['service'][0]]
        self.pt_tunnel = [self.tunnel_paloalto]
        self.createPtTunnel()
        self.verifyTunnelUp()
        """

        # Create Symantec tunnel
        self.ike_preshared_key = lab_credentials.get('ipsec_psk')
        self.ike_auth = self.ike_auth_data[0]  # sha1
        self.ike_encryption = self.ike_encryption_data[2]  # aes256
        self.ike_dh = self.ike_dh_data[0]  #2
        self.ike_lifetime = self.ike_lifetime_data[0]  #1440
        self.ike_dpd_delay = self.ike_dpd_delay_data[0]  #300
        self.ike_dpd_retry = self.ike_dpd_retry_data[0]  #5
        self.ike_identifier_type = self.ike_identifier_type_data[1]  # address
        self.ike_identifier = self.public_ip[0]  # <redacted-ip>
        self.ike_mode = self.ike_mode_data[1]  # main
        self.ipsec_auth = self.ipsec_auth_data[0]  # sha1
        self.ipsec_encryption = self.ipsec_encryption_data[0]  # null
        self.ipsec_pfs_enable = False
        self.ipsec_pfs = self.ipsec_pfs_data[0] #14
        self.ipsec_replay = self.ipsec_replay_data[0] #1024
        self.ipsec_lifetime = self.ipsec_lifetime_data[0]  #480
        self.ipsec_lifebytes = self.ipsec_lifebytes_data[0]  #0
        self.remote_ip = self.drive_data['symantec_remote_ip']
        self.ike_identifier_remote = self.remote_ip
        self.service = [self.drive_data['service'][0]]
        self.pt_tunnel = [self.tunnel_symantec]
        self.createPtTunnel()
        self.verifyTunnelUp()

        # Create Zscaler tunnel
        self.ike_preshared_key = lab_credentials.get('ipsec_psk')
        self.ike_auth = self.ike_auth_data[0]  # sha1
        self.ike_encryption = self.ike_encryption_data[2]  # aes256
        self.ike_dh = self.ike_dh_data[0]  #2
        self.ike_lifetime = self.ike_lifetime_data[0]  #1440
        self.ike_dpd_delay = self.ike_dpd_delay_data[0]  #300
        self.ike_dpd_retry = self.ike_dpd_retry_data[0]  #5
        self.ike_identifier_type = self.ike_identifier_type_data[1]  # address
        self.ike_identifier = self.public_ip[0]  # <redacted-ip>
        self.ike_mode = self.ike_mode_data[1]  # main
        self.ipsec_auth = self.ipsec_auth_data[0]  # sha1
        self.ipsec_encryption = self.ipsec_encryption_data[0]  # null
        self.ipsec_pfs_enable = False
        self.ipsec_pfs = self.ipsec_pfs_data[0] #14
        self.ipsec_replay = self.ipsec_replay_data[0] #1024
        self.ipsec_lifetime = self.ipsec_lifetime_data[0]  #480
        self.ipsec_lifebytes = self.ipsec_lifebytes_data[0]  #0
        self.remote_ip = self.drive_data['zen']
        self.ike_identifier_remote = self.remote_ip
        self.service = [self.drive_data['service'][0]]
        self.pt_tunnel = [self.tunnel_zscaler]
        self.createPtTunnel()
        self.verifyTunnelUp()

        self.pt_tunnel = [self.tunnel_symantec, self.tunnel_zscaler]
        self.runFlowTest()

        self.adminDownTunnel(self.tunnel_zscaler)
        self.pt_tunnel = [self.tunnel_symantec, self.tunnel_symantec]
        self.runFlowTest()

        self.adminDownTunnel(self.tunnel_zscaler, down=False)
        self.pt_tunnel = [self.tunnel_symantec, self.tunnel_zscaler]
        self.runFlowTest()

        self.pt_tunnel = ['Policy Drop', 'Policy Drop']
        self.route_lan_routing = ''
        self.adminDownTunnel(self.tunnel_symantec)
        self.adminDownTunnel(self.tunnel_zscaler)
        self.runFlowTest()

    def sendFlows(self):
        self.step.genStep("Send 2 flows to the same domain name: curl --limit-rate 1B -k -L %s." % self.domain_name)
        self.tg['tgsess'].execute("nohup curl --limit-rate 1B -k -L %s &" % self.domain_name)
        self.tg['tgsess'].execute("nohup curl --limit-rate 1B -k -L %s &" % self.domain_name)
        self.step.genInfo("Sleep 3 seconds.")
        time.sleep(3)

    def runFlowTest(self):
        flag_flow1 = False
        flag_flow2 = False
        for i in range(20):
            self.step.genStep("Loop #%s." % (i+1))
            self.sendFlows()

            for tunnel in self.pt_tunnel:
                self.route_wan_routing = tunnel
                flag_flow1 = self.verifyFlowDetail(count=2, index=0)
                if flag_flow1: break
            if flag_flow1 == False:
                self.step.genStep("The first flow is not as expected.")
                self.abortFlows()
                self.step.genInfo("Sleep 10 seconds.")
                time.sleep(10)
                continue
            else:
                self.step.genStep("The first flow is as expected.")
            tunnels = list(self.pt_tunnel)
            tunnels.remove(tunnel)
            self.route_wan_routing = tunnels[0]
            flag_flow2 = self.verifyFlowDetail(count=2, index=1)
            self.abortFlows()

            if flag_flow2:
                self.step.genStep("The second flow is as expected.")
                break
            else:
                self.step.genStep("The second flow is not as expected.")
                self.step.genInfo("Sleep 10 seconds.")
                time.sleep(10)
                continue
        assert_true(flag_flow1 and flag_flow2)
