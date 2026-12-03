import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_zone_based_firewall_with_non_default_zone_not_assign_zone_in_deployment_bio_destination_nat
]
class TestZoneBasedFirewallWithNonDefaultZoneNotAssignZoneInDeploymentBIODestNAT(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-53375: Create a rule with destination nat ip and verify that it works
    author: Roxanne

    """
    def init(self):
        self.tab = "LAN DNAT"
        self.nat_type = "dest-nat"
        self.direction = "inbound"
        # choose "any" in UI
        self.src_subnet = ("0.0.0.0/0")
        self.dst_subnet = (lab_credentials.get('ip_2396') + "/32")
        self.trans_src = ""
        self.trans_dst = self.tgb['datapath_ip'] + '/32'

        self.zones = ['Business']
        self.business = "Business"
        self.zbf_zone_id = "1"
        self.overlay_zone_id = "0"

    def test_zone_based_firewall_with_non_default_zone_not_assign_zone_in_deployment_bio_destination_nat(self):
        self.configNewFirewallZoning(enable=False)
        self.systemVxoaBranchNatZoneBasedFirewallTemp()

    def after(self):
        self.delFirewallZones()
        self.zbf_zone_id = "0"
        self.setInterfaceZone()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()

    def configNATPool(self, sp):
        pass

    def sendTraffic(self):
        assert_true(self.verifyFlowsCount(0, self.tga['datapath_ip'], self.nat_ip))
        self.step.genStep("Send ping traffic from tga to nat ip.")
        self.step.genInfo(self.tga['tgsess'].execute('ping %s &' % self.nat_ip))
        time.sleep(3)

    def abortTraffic(self):
        self.step.genStep("Abort traffic.")
        self.tga['tgsess'].execute('killall -9 ping')

    def configureSecurityPolicy(self):
        self.step.genStep("Configure security policy")
        # business to default
        self.spsessions[0].execute("sec-map 1_0 10 match matchstr either_ip:%s" % self.dst_subnet)
        self.spsessions[0].execute("sec-map 1_0 10 set action:deny")
        self.spsessions[0].execute("sec-map 1_0 10 misc rule:enable,logging:disable,logging_priority:0")

    def addOverlays(self):
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        #zones_rest = getGmsRestSession(GmsRestURL.ZONES)
        #business_zoneid = int(zones_rest.keys()[zones_rest.values().index({'name': self.business})])
        ol_business = {'name': self.business,
                       'wanPorts': {"primary": ['1'], "backup": []},
                       'zoneId': int(self.overlay_zone_id),
                       'overlayFallbackOption': '1',
                       'match': {
                           "overlayAcl": "{\"data\":{\"Overlay_Business\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"},
                       "internetPolicy": {"policyList": ["backhaul_via_overlay"],"localBreakout": {"primary": [],"backup": []}}
                       }

        ol_id = self.gmsrest.addOverlay(ol_business)

        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        nepks_selected = [x['nePk'] for x in [x for x in appliances if x['hostName'] in self.sps_name]]
        self.gmsrest.addApplyOverlays(nepk=nepks_selected, overlayid=ol_id)
        time.sleep(30)

        self.step.genStep("Apply this overlay to both appliances, wait for a few seconds for overlay settings ready.")
        self.verifyTunnelsUpCount(self.spsessions, 2, loops=30, interval=15, passthroughinclude=False)

    def verifyFlowWithSecurityPolicy(self):
        self.step.genStep("Verify NAT info")
        details_all = self.getFlowDetailRest(self.tga['datapath_ip'], self.nat_ip, '0', self.sps[0])
        details = details_all['NAT'][self.tab]

        self.step.genInfo("Verify  NAT type: Actual: %s, Expected: %s." % (details['NAT type'], self.nat_type))
        assert_equal(details['NAT type'], self.nat_type)

        self.step.genInfo("Verify  NAT direction: Actual: %s, Expected: %s." % (details['NAT direction'], self.direction))
        assert_equal(details['NAT direction'], self.direction)

        self.step.genInfo("Verify  NAT IP: Actual: %s, Expected: %s." % (details['NAT IP'], self.nat_ip))
        assert_equal(details['NAT IP'], self.nat_ip)

        self.step.genInfo("Verify  Original IP: Actual: %s, Expected: %s." % (details['Original IP'], self.tgb['datapath_ip']))
        assert_equal(details['Original IP'], self.tgb['datapath_ip'])

        self.step.genInfo("Verify  Priority: Actual: %s, Expected: %s." % (details['Priority'], self.priority))
        assert_equal(int(details['Priority']), self.priority)

        self.step.genStep("Verify Security policy")
        details = details_all['General']['Security']
        self.step.genInfo("Verify  Action: Actual: %s, Expected: %s." % (details['Action'], "Deny"))
        assert_equal(details['Action'], "Deny")