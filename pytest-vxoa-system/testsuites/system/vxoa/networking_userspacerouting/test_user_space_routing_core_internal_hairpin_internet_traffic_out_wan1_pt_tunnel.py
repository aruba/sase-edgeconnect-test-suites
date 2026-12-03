import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_usr_core,
    pytest.mark.networking_userspacerouting,
    pytest.mark.test_user_space_routing_core_internal_hairpin_internet_traffic_out_wan1_pt_tunnel
]
class TestUserSpaceRoutingCoreInternalHairpinINternetTrafficOutWan1PtTunnel(SystemVxoaUserSpaceRoutingTemp, TestCase):
    """
    VXOA-43892: Backhaul Internet traffic from spoke to HUB; route out to wan1 interface using WAN1_Passthru_tunnel; verify original flow (HAIRPIN1) & Partner flow (HAIRPIN2) both matches same overlay policy.  Moreover, Internet bound traffic should leave out via wan1 PT tunnel.
                HUB & Spoke overlay
                Preferred Policy Order
                                Backhaul via overlay
                                breakout locally (choose wan1 PT tunnel)
                                drop
                Advertise 0.0.0.0/0 route from HUB
                Generate Internet traffic from TG behind branch appliance.
    author: yizhang
    """
    """
    Note:
    HAIRPIN1 and HAIRPIN2 flows are displayed. But the outbound tunnel for HAIRPIN2 displays "pass-through..." 
    not the overlay passthrough tunnel "Passthrough_MPLS_test". Is it expected? In addition, change "Break Out 
    Locally Using These Interfaces"(select MPLS or Internet) option will not affect the flow forwarded direction, 
    unless you change the nexthop of subnet. Is it expected?

    Answer from Mahendra:
    I filed a bug VXOA-43330 for this, but for now this is expected behavior.  This is a tunnel-to-passthru hairpin.
    """

    def init(self):
        self.sps_name = ['c1', 'b1']
        self.tgs_name = ['tgb4']
        self.vrs_name = ['VR11']
        self.destine_host = (lab_credentials.get('ip_1095'))
        self.nexthop = self.tb_params['VR14-G2']
        # Configure internet policy to use MPLS(Wan0, label id 1) as primary for break out locally interface
        self.conf_ol_data = {'internetPolicy': {'policyList': ['backhaul_via_overlay', 'local_breakout'],
                                                'localBreakout': {'backup': [], 'primary': ['1']}}}

    def test_user_space_routing_core_internal_hairpin_internet_traffic_out_wan1_pt_tunnel(self):
        self.systemVxoaUserSpaceRoutingCoreInternalHairpinInterentTraffic()

    def addSubnets(self):
        self.step.genStep("Add subnet %s nexthop %s'." % (self.destine_host, self.nexthop))
        self.spsessions[0].execute("subnet %s/32 nexthop %s" % (self.destine_host, self.nexthop))
        self.verifySubnetUP(self.destine_host, self.nexthop)

    def sendTraffic(self):
        self.step.genStep("Send traffic to %s." % self.destine_host)
        self.tgs[0]['tgsess'].execute("ping %s > /dev/null &" % self.destine_host)
        time.sleep(3)

    def restore(self):
        self.configVrRoutes(self.vrs[0]['vr_sess'], self.destine_host + "/32", add=False)

        self.gms_rest.removeApplyOverlay()
        self.gms_rest.delOverlays()
        self.setInternalSubnets([])
        self.enableIpslaRule(True)
        if self.beyond_87:
            self.step.genStep("Restore all appliances to Role Mesh.")
            postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % self.hub_spid, {"id": self.hub_spid, "networkRole": 0})

    def before(self):
        self.configVrRoutes(self.vrs[0]['vr_sess'], self.destine_host+"/32", add=False)
        self.configVrRoutes(self.vrs[0]['vr_sess'], self.destine_host+"/32", self.tb_params['vxb1-bvi0-ip'], True)