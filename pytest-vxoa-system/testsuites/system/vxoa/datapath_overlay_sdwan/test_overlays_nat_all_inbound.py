import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers


pytestmark = [
    pytest.mark.systemtest_vxoa_overlay,
    pytest.mark.overlays_sd_wan,
    pytest.mark.test_overlays_nat_all_inbound
]
class TestOverlaysNatAllInbound(SystemVxoaOverlaysSDWANHighAvailabilityBondingPolicyTorture, FlowsHelpers, TestCase):
    """
    VXOA-49562: Firstbank: Upgrade to <redacted-ip> disables NAT
    author: ytan
    """

    def init_sps(self):
        self.spa = "a"
        self.spb = "b"

    def init(self):
        self.step.genInfo("Tunnel setting enabled before SDWAN Job runs")
        rest_data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        rest_data["overwriteExistingTunnels"] = True
        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, rest_data)
        time.sleep(10)

        self.step.genStep("Change Overlay Manager Settings tunnel to ipsec udp")
        data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        for i, info in enumerate(data["settings"]):
            data["settings"][info]["mode"] = "ipsec_udp"
        res = postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, data)
        self.step.genInfo("Overlay Manager Settings tunnel to ipsec udp: %s" % res)

        self.tgs = createSpecificTgInfos(["tgb1"])  # This name is from Components section
        self.wanemsessions = [createWanemCliSession(0)]
        self.loss = [["", ""],
                     ["", ""]
                    ]
        self.expect_lost_ratio = 0
        self.isBoost = False
        self.spsession_shell = ApplianceSession(self.sps[0])

    def before(self):
        pass

    def test_overlays_nat_all_inbound(self):
        self.systemVxoaOverlaysSDWANHighAvailabilityBondingPolicyTorture()

    def systemVxoaOverlaysSDWANHighAvailabilityBondingPolicyTorture(self):
        self.add_Apply_Overlay()
        self.spsessions[0].execute("system nat-all-inbound nat-ip %s fallback enable" % self.tb_para["vxa-lan0-ip"])
        self.spsessions[0].execute("wr m")

        applianceCliToShell(self.spsession_shell)
        self.spsession_shell.execute('tail -f /var/log/messages | grep "ERR"', timeout=5)

        self.send_traffic_monitor_error()
        output = self.spsession_shell.execute('\003')
        applianceShellToCli(self.spsession_shell)
        """
        Jun 14 00:49:33 2019 OFFSHORE7-VXA tunneld[1997]: TID 1122498880: [tunneld.ERR]: policy_nat_get_ip_and_port: Unable to allocate a port on NAT IP:10.16.47.10.
        Jun 14 00:49:33 2019 OFFSHORE7-VXA tunneld[1997]: TID 1122498880: [tunneld.ERR]: policy_nat_get_ip_and_port: Unable to allocate a port on NAT IP:10.16.47.10.
        Jun 14 00:49:33 2019 OFFSHORE7-VXA tunneld[1997]: TID 1122498880: [tunneld.ERR]: policy_nat_get_ip_and_port: Unable to allocate a port on NAT IP:10.16.47.10.
        Jun 14 00:49:33 2019 OFFSHORE7-VXA tunneld[1997]: TID 1122498880: [tunneld.ERR]: policy_nat_get_ip_and_port: Unable to allocate a port on NAT IP:10.16.47.10.
        Jun 14 00:49:33 2019 OFFSHORE7-VXA tunneld[1997]: TID 1122498880: [tunneld.ERR]: policy_nat_get_ip_and_port: Unable to allocate a port on NAT IP:10.16.47.10.
        Jun 14 00:49:33 2019 OFFSHORE7-VXA tunneld[1997]: TID 1122498880: [tunneld.ERR]: policy_nat_get_ip_and_port: Unable to allocate a port on NAT IP:10.16.47.10.
        Jun 14 00:49:33 2019 OFFSHORE7-VXA tunneld[1997]: TID 1122498880: [tunneld.ERR]: policy_nat_get_ip_and_port: Unable to allocate a port on NAT IP:10.16.47.10.
        Jun 14 00:49:33 2019 OFFSHORE7-VXA tunneld[1997]: TID 1122498880: [tunneld.ERR]: policy_nat_get_ip_and_port: Unable to allocate a port on NAT IP:10.16.47.10.
        """
        assert_true("policy_nat_get_ip_and_port" not in output)

        self.after()

    def send_traffic_monitor_error(self):
        self.step.genStep("Trigger nmap on wanem and tgb to scan port.")
        self.tgs[0]["tgsess"].execute("nmap -p 1-65535 %s" % self.tb_para["tga1-eth1"], timeout=100)
        self.wanemsessions[0].execute("nmap -p 1-65535 %s" % self.tb_para["tga1-eth1"], timeout=100)

    def tearDown_Case(self):
        self.spsession_shell.close()

    def add_Apply_Overlay(self):
        self.step.genStep("Delete all tunnels.")
        deleteTunnel(self.spsessions)

        self.step.genStep('Configure interface labels')
        self.restoreInterfaces(self.spsessions, self.sps)

        self.step.genStep("Delete all route policies.")
        list(map(lambda x: deleteRoutePolicies(x), self.spsessions))

        self.step.genStep("Add acl on both appliances.")

        sp_version = getApplianceVersion(self.spsessions[0])
        self.step.genStep('Get spa version: %s' % sp_version)
        if sp_version == '8.0':
            for spsession in self.spsessions:
                spsession.execute('no access-list %s' % self.acl_name)
                spsession.execute("access-list sdwan_acl 10 permit protocol ip any-ipv4 any-ipv4")
        else:
            for spsession in self.spsessions:
                spsession.execute('no access-list %s' % self.acl_name)
                spsession.execute("access-list %s 10 permit matchstr any" % self.acl_name)

        self.step.genStep("Configure lables for interfaces in Deployment page on both appliances.")
        self.gmsrest.pushLabels()

        self.ol = genRandomChar("alphabet", 8)
        self.step.genStep(
            "Add a new overlay '%s' with Boost License set to %s and apply it to appliances." % (self.ol, self.isBoost))
        lan_labels = self.gmsrest.getLANLabels()
        wan_labels = self.gmsrest.getWANLabels()
        data = {"name": self.ol, "match": {"acl": self.acl_name},
                'boostTraffic': self.isBoost,
                "overlayFallbackOption": 1,
                "wanPorts": {
                    "primary": [wan_labels[self.drive_data['wan_labels'][0]], wan_labels[self.drive_data['wan_labels'][1]]],
                    "backup": []}}
        self.ol_id = self.gmsrest.addOverlay(data)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)

        self.step.genStep("Verify overlay(count:1)/underlay(count:2) tunnels are applied by overlay.")
        self.tCli.verifyTunnelsUpCount(self.spsessions[0], max_tun=3, loops=40, interval=20)
        self.step.genStep("Wait for 60 secs.")
        time.sleep(60)


