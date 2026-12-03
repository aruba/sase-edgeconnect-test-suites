import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers, DhcpHelpers
import ipaddress

pytestmark = [
    pytest.mark.systemtest_vxoa_inline_router_sanity,
    pytest.mark.datapath_sanity_dhcp,
    pytest.mark.datapath_dhcpclient,
    pytest.mark.TestDhcpClientForWan0Wan1
]
class TestDhcpClientForWan0Wan1(FlowsHelpers, DhcpHelpers, TestCase):
    """
    vxoa-3206:Verify appliance could receive IP for wan0 and wan1 from DHCP server.
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        # Nodes info for both appliances
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        # CLI Sessions for both appliances
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.wansession = createWanemCliSession()
        self.tgs = createAllTgInfos()
        self.gmsrest = GmsRest()
        self.fname = 'vxoa-3206'
        tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.wan0_subnet = re.findall(r'.*\.', tb_para['SP1_APPIP'])[0] + '0'
        self.wan1_subnet = re.findall(r'.*\.', tb_para['SP3_APPIP'])[0] + '0'
        self.deviation = 0.3
        self.beyond814 = compareApplianceVersion(self.spsessions[0], "8.1.4")
        # self.ol_id = list(self.gmsrest.getApplyOverlays().keys())[0]
        overlays = list(self.gmsrest.getApplyOverlays().keys())
        if overlays:
            self.ol_id = overlays[0]
        else:
            self.ol_id = []
        self.ol = genRandomChar("alphabet", 8)
        self.tunnel_overlay = "to_%s_%s" % (self.sps[1]['name'], self.ol)
        self.tunnel_mpls = "to_%s_MPLS-MPLS" % self.sps[1]['name']
        self.tunnel_internet = "to_%s_Internet-Internet" % self.sps[1]['name']
        self.addInterfaceLabels()

    def __verifyFlows(self, tunnels):
        org_traffic = []
        aft_traffic = []
        for t in tunnels:
            response = self.spsessions[0].execute("show tunnel %s" % t)
            org_traffic.append(int(re.findall(r'LAN Rx Bytes:\s+(\S+)', response)[0]))
        self.step.genInfo("Wait for 1 minute.")
        time.sleep(60)
        for t in tunnels:
            response = self.spsessions[0].execute("show tunnel %s" % t)
            aft_traffic.append(int(re.findall(r'LAN Rx Bytes:\s+(\S+)', response)[0]))
        amount = [aft_traffic[x] - org_traffic[x] for x in range(len(tunnels))]
        self.step.genInfo("Traffic amount for tunnels %s in the past 1 minute: %s" % (tunnels, amount))
        return amount

    def _verifyFlowsData(self, tunnels):
        k_average = []
        for i in tunnels:
            tunnels_act = self.__getTunnelByOverlay(self.spsessions[0], i)
            k_index = 0
            for j in range(3):
                k = appliancePost('stats/realtimeStats', {"type": "tunnel", "name": tunnels_act, "filter": "0"})
                k_index += (k['WTX_BYTES'][0][1] + k['OHEAD_WTX_BYTES'][0][1])
                time.sleep(5)
            k_average.append(k_index)
        amount = [k_average[x]/3 for x in range(len(tunnels))]
        self.step.genInfo("Traffic amount for tunnels %s in the past 20 seconds: %s" % (tunnels, amount))
        return amount

    def __verifyFlowLoadBalanced(self):
        self.step.genStep("Verify flows are load balanced.")
        amount = self._verifyFlowsData([self.tunnel_overlay, self.tunnel_mpls, self.tunnel_internet])
        self.step.genInfo("Traffic through wan0 tunnel approches to traffic through wan1 tunnel.")
        assert_true(abs(1 - float(amount[1]) / float(amount[2])) < self.deviation)
        self.step.genInfo("Traffic through overlay tunnel approches to the addition traffic of wan0 and wan1.")
        assert_true(abs(1 - float(amount[0]) / float(amount[1] + amount[2])) < self.deviation)

    def __stopDhcpdService(self):
        self.step.genStep("Stop dhcpd service on wanem and wait for few minutes.")
        # Switch appliance to shell to capture logs
        applianceCliToShell(self.spsessions[0])
        self.wansession.execute("service dhcpd stop")
        self.spsessions[0].execute("nohup tail -f /var/log/messages|grep -i dhcp > %s &" % self.fname)
        time.sleep(300)
        self.spsessions[0].execute("killall -9 tail")
        self.log = self.spsessions[0].execute("cat %s" % self.fname)
        self.spsessions[0].execute("rm -f %s" % self.fname)
        applianceShellToCli(self.spsessions[0])

    def __getTunnelByOverlay(self, spsession, overlay):
        ret = spsession.execute("show tunnel %s" % overlay)
        name = re.findall("%s\((.*\))" % overlay, ret)[0].split(")")[0]
        return name

    def test_DhcpClientForWan0Wan1(self):
        self.step.genStep("Enable DHCP for wan0 and wan1.")
        self.enableDHCP(self.spsessions[0], self.sps[0], 'wan0')
        self.enableDHCP(self.spsessions[0], self.sps[0], 'wan1')
        
        self.step.genStep("Re-configured applied overlay to make flows are load-balanced.")
        # Remove the old overlay
        # Primary wan - MPLS, backup wan - Internet
        # Link Bonding Policy - High Availability

        self.gmsrest.removeApplyOverlay()
        # Add a new overlay and apply
        # Primary wan - MPLS, Internet
        # Link Bonding Policy - High Throughput(load-balance)
        wan_labels = self.gmsrest.getWANLabels()
        lan_labels = self.gmsrest.getLANLabels()

        data = {"name": self.ol, "match": {"interfaceLabel": lan_labels[self.drive_data['lan_labels'][0]]}, 'bondingPolicy': 3,
                "wanPorts": {"primary": [wan_labels[self.drive_data['wan_labels'][0]], wan_labels[self.drive_data['wan_labels'][1]]],"backup": []}}
        self.ol_id_new = self.gmsrest.addOverlay(data)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id_new)
        time.sleep(60)
        
        self.step.genStep("Verify both of wan0 and wan1 are able to receive IP from DHCP server.")
        list(map(lambda x: x.close(), self.spsessions))
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        response = self.spsessions[0].execute("show interface wan0")
        dhcp_ip = re.findall(r'IP[v4]* address:\s+(\S+)', response)[0]
        assert_true(ipaddress.ip_address(str(dhcp_ip)) in ipaddress.ip_network(str(self.wan0_subnet + '/24')))
        response = self.spsessions[0].execute("show interface wan1")
        dhcp_ip = re.findall(r'IP[v4]* address:\s+(\S+)', response)[0]
        assert_true(ipaddress.ip_address(str(dhcp_ip)) in ipaddress.ip_network(str(self.wan1_subnet + '/24')))
        
        self.step.genStep("Verify 1 overly tunnel and 2 underlay tunnels are generated.")
        self.verifyTunnelsUpCount(self.spsessions, 3)

        self.step.genInfo("Sleeping for 60 secs")
        time.sleep(60)
        
        self.step.genStep("Send flows from tga to tgb.")
        sendTrafficsOnPortsByTcpPerf(self.tgs[1], self.tgs[0], ['2401'], number=4)

        self.step.genStep("Sleep 60 seconds")
        time.sleep(60)

        self.__verifyFlowLoadBalanced()

        self.__stopDhcpdService()

        self.step.genStep("Verify wan0 is down.")
        # For 8.1.4:
        # [admin@systest3-vxa root]# tail -f /var/log/messages|grep -i dhcp
        # Feb 18 06:23:08 2016 systest3-vxa tunneld[2205]: TID 140226999588640: [tunneld.NOTICE]: Received DHCP OVERRIDE SET action...
        # Feb 18 06:23:08 2016 systest3-vxa tunneld[2205]: TID 140226999588640: [tunneld.NOTICE]: ctun_dhcp_response_handler: [0] ifname = wan0 (string)
        # Feb 18 06:23:08 2016 systest3-vxa tunneld[2205]: TID 140226999588640: [tunneld.NOTICE]: ctun_dhcp_response_handler: [1] enabled = false (bool)
        # For 8.1.5:
        # Apr 20 14:34:58 2017 SYSTEST3-VXA tunneld[2019]: TID 140211048142624: [tunneld.NOTICE]: ctun_dhcp_response_handler: [0] ifname = wan0 (string)
        # Apr 20 14:34:58 2017 SYSTEST3-VXA tunneld[2019]: TID 140211048142624: [tunneld.NOTICE]: ctun_dhcp_response_handler: [1] is_dhcp = true (bool)
        # Apr 20 14:34:58 2017 SYSTEST3-VXA tunneld[2019]: TID 140211048142624: [tunneld.NOTICE]: ctun_dhcp_response_handler: [2] enabled = false (bool)

        if self.beyond814:
            assert_true("[0] ifname = wan0 (string)" in self.log)
            assert_true("[1] is_dhcp = true (bool)" in self.log)
            assert_true("[2] enabled = false (bool)" in self.log)
        else:
            assert_true("Received DHCP OVERRIDE SET action" in self.log)
            assert_true("[0] ifname = wan0 (string)" in self.log)
            assert_true("[1] enabled = false (bool)" in self.log)

        self.step.genStep("Verify flows are all transmitted via wan1 tunnel.")

        #amount = self.__verifyFlows([self.tunnel_overlay, self.tunnel_internet])
        amount = self._verifyFlowsData([self.tunnel_overlay, self.tunnel_internet])
        self.step.genInfo("Traffic through overlay tunnel approches to traffic through wan1 tunnel.")
        assert_true(abs(1 - float(amount[0])/float(amount[1])) < self.deviation)

    def addInterfaceLabels(self):
        set_labels = {
            "wan": {
                "1": {
                    "name": "MPLS",
                    "active": True,
                    "topology": 0
                },
                "2": {
                    "name": "Internet",
                    "active": True,
                    "topology": 0
                },
                "3": {
                    "name": "LTE",
                    "active": True,
                    "topology": 0
                }
            },
            "lan": {
                "4": {
                    "name": "Voice",
                    "active": True,
                    "topology": 0
                },
                "5": {
                    "name": "Data",
                    "active": True,
                    "topology": 0
                }
            }
        }
        for i in range(6, 16):
            set_labels["wan"][str(i)] = {"name": "MPLS" + str(i - 6), "active": True, "topology": 0}
        postGmsRestSession(GmsRestURL.GMS_INTERFACELABELS, set_labels)
        self.gmsrest.pushLabels()


    def tearDown(self):
        try:
            abortSendTrafficsByTcpPerf(self.tgs[1], self.tgs[0])
            clearAllTgInfos(self.tgs)
            # Re-apply the original overlay settings
            self.restoreInterfaces(self.spsessions, self.sps)
            self.gmsrest.removeApplyOverlay()
            if self.ol_id:
                self.gmsrest.addApplyOverlays(overlayid=self.ol_id)
                self.verifyTunnelsUpCount(self.spsessions, 3)
            self.gmsrest.delOverlays(self.ol_id_new)
            list(map(lambda x: x.close(), self.spsessions))
            self.wansession.execute("service dhcpd start")
            closeWanemCliSession(self.wansession)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
