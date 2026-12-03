import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_usr_core,
    pytest.mark.networking_userspacerouting,
    pytest.mark.test_user_space_routing_core_internal_hairpin_internet_traffic_out_3rd_party_ipsec_tunnel
]
class TestUserSpaceRoutingCoreInternalHairpinINternetTrafficOut3rdPartyIpsecTunnel(SystemVxoaUserSpaceRoutingTemp, TestCase):
    """
    VXOA-43893: Backhaul Internet traffic from spoke to HUB; using service route out to 3rd Party IPSec tunnel; verify original flow (HAIRPIN1) & Partner flow (HAIRPIN2) & both matches same overlay policy.  Moreover, Internet bound traffic should leave out over 3rd party IPSec tunnel. (<redacted-ip> & above only).
                HUB & Spoke overlay
                Configure 3rd Party IPSec tunnel in HUB appliance under PASSTHRU tunnel tab, and configure service (e.g, Zscaler)
                Preferred Policy Order
                                Backhaul via overlay
                                PT tunnel service (Zscaler)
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
        self.tgs_name = ['tgb5']
        self.vrs_name = ['VR12']
        self.destine_host = (lab_credentials.get('ip_1095'))
        self.nexthop = self.tb_params['VR14-G2']
        self.service_name = 'Zscaler'
        self.service_id = 'service_1'
        self.pt_tunnel = 'to_%s' % self.service_name.lower()
        # Configure internet policy to use PT tunnel service (Zscaler)
        self.conf_ol_data = {'internetPolicy': {"policyList": ["backhaul_via_overlay", self.service_id]}}
        self.exp_tunnel_count = 4

    def systemVxoaUserSpaceRoutingCoreInternalHairpinInterentTraffic(self, beyond_version=(lab_credentials.get('ip_0333'))):
        if compareApplianceVersion(self.spsessions[0], beyond_version):
            self.before()

            self.configLabels()
            self.addSubnets()
            self.enableInternalHairpin()
            self.disableEnforceOverlay()
            self.setInternalSubnets([self.drive_data['internal_subnets'][0]])
            self.enableIpslaRule(False)
            self.applyOverlayWithHub()
            if self.beyond820:
                self.exp_tunnel_count = 3
                self.verifyTunnelsUpCount([self.spsessions[0]], self.exp_tunnel_count, passthroughinclude=False)
            time.sleep(10)
            self.sendTraffic()
            self.verifyOriginalPartnerFlows()
            self.abortTraffic()

            self.after()
        else:
            self.step.genStep("Test case should be executed on higher version %s+." % beyond_version)

    def test_user_space_routing_core_internal_hairpin_internet_traffic_out_3rd_party_ipsec_tunnel(self):
        self.systemVxoaUserSpaceRoutingCoreInternalHairpinInterentTraffic(beyond_version='8.1.8')

    def before(self):
        self.setServiceName({})
        self.setServiceName({self.service_id:{"name":self.service_name}})
        self.create3rdPartyIPSecPtTunnel()

        self.configVrRoutes(self.vrs[0]['vr_sess'], self.destine_host + "/32", add=False)
        self.configVrRoutes(self.vrs[0]['vr_sess'], self.destine_host + "/32", self.tb_params['vxb1-bvi1-ip'], True)

    def create3rdPartyIPSecPtTunnel(self):
        self.step.genStep("Create a 3rd party ipsec passthrough tunnel with service %s." % self.service_name)
        self.spsessions[0].execute("interface tunnel %s create %s %s 100 auto ipsec_ip" % (self.pt_tunnel, self.tb_params['vxc1-wan0-ip'], self.tb_params['vxb1-bvi0-ip']))
        self.spsessions[0].execute("interface tunnel %s admin up" % self.pt_tunnel)
        self.spsessions[0].execute("interface tunnel %s peer-name %s" % (self.pt_tunnel, self.service_name))
        self.spsessions[1].execute("interface tunnel %s create %s %s 100 auto ipsec_ip" % (self.pt_tunnel, self.tb_params['vxb1-bvi0-ip'], self.tb_params['vxc1-wan0-ip']))
        self.spsessions[1].execute("interface tunnel %s admin up" % self.pt_tunnel)
        self.spsessions[1].execute("interface tunnel %s peer-name %s" % (self.pt_tunnel, self.service_name))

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
        self.setServiceName({})
        if self.beyond_87:
            self.step.genStep("Restore all appliances to Role Mesh.")
            postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % self.hub_spid, {"id": self.hub_spid, "networkRole": 0})