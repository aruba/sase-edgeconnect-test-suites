import lab_credentials
import pytest
import time

from api.common.cli_dependency import *
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re

pytestmark = [
    pytest.mark.systemtest_vxoa_snat,
    pytest.mark.networking_local_breakout,
    pytest.mark.test_internet_traffic_local_breakout_with_ha
]
class TestInternetTrafficLocalBreakOutWithHA(SystemVxoaVLANScalabilityTemp, TestCase):
    """
    VXOA-52052: HA tunnel went down, the flow was dropped but not resuming when the tunnel came back up because the flow was not getting reclassified.
		HA,Local Breakout.
    author: ytan
    """
    def test_internet_traffic_local_breakout_with_ha(self):
        self.systemVxoaVLANScalabilityTemp()

    def systemVxoaVLANScalabilityTemp(self):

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

        self.step.genStep(
            "1. Configure BIOs with 'Overlay ACL-Appliance ACL' and WAN bonding policies matching the LAN and WAN labels.")
        for spsession in self.spsessions:
            self.deleteAcl(spsession)
            self.acl_name = "acl_yotan"
            self.ol_name = "ol_yotan"
            spsession.execute("no access-list %s" % self.acl_name)
            spsession.execute("access-list %s 10 permit matchstr any" % self.acl_name)

        overlay_data = {"name": self.ol_name, "topology": {"topologyType": 1, "hubs": [], "useRegions": False},
                        "match": {"acl": self.acl_name},
                        "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
                        "wanPorts": {"primary": ["1"], "backup": []},
                        "bondingPolicy": self.bonding_policy,
                        "useBackupOnBrownout": False, "trafficClass": "1",
                        "tunnelUsagePolicy": {},
                        "boostTraffic": False, "overlayFallbackOption": "label_3", "lanDscp": "trust-lan",
                        "wanDscp": "be",
                        "internetPolicy": {"policyList": ["local_breakout", "backhaul_via_overlay"],
                                           "localBreakout": {"primary": ["3"], "backup": []}}}
        self.createOverlay(overlay_data)

        self.step.genInfo("Wait for the Tunnels to come up")
        time.sleep(120)

        self.step.genStep("Verify 4 tunnels are applied by overlay on spa.")
        self.tCli.verifyTunnelsUpCount(self.spsessions[0], max_tun=4, loops=50, interval=20)

        #use auto6-tga as server
        output = self.tgs[0]["tgsess"].execute("ifconfig eth1",timeout=200)
        if (lab_credentials.get('ip_1427')) in output:
            pass
        else:
            self.tgs[0]["tgsess"].execute("yes | cp -rf /root/network_backup/inline/*eth* /etc/sysconfig/network-scripts/")
            self.tgs[0]["tgsess"].execute("service network restart", timeout=100)
        self.tgs[0]["tgsess"].execute(("ip route add %s/32 via  " + lab_credentials.get('ip_1420') + " dev eth1") % self.tgs[1]["mgmt_addr"])

        self.step.genInfo("Wait for the Tunnels to stabilize")
        time.sleep(60)

        self.step.genStep("Send traffic and verify it goes through Passthrough_LTE_ForHA.")
        self.tgs[1]["tgsess"].execute("nohup iperf -u -s -p 10000 &")

        self.tgs[0]["tgsess"].execute(("ip route del " + lab_credentials.get('ip_2180') + "/24 dev eth0"))
        self.tgs[0]["tgsess"].execute("nohup iperf -u -c %s -b 1k -p 10000 -t 600 &" % self.tgs[1]["mgmt_addr"])
        self.checkTraffic(tunnel_name="Passthrough_LTE_ForHA")

        self.step.genStep("Remove passthrough tunnel on wan1.")
        self.spsessions[1].execute("no interface tunnel %s" % self.getTunnelRealName(self.spsessions[1], "Passthrough_LTE_ForHA"))

        self.step.genStep("Flow should be dropped because passthrough tunnel on wan1 is removed.")
        self.checkTraffic(tunnel_name="Drop")

        self.step.genInfo("Waiting 60 seconds to check traffic back to passthrough tunnel.")
        time.sleep(60)
        self.step.genStep("After a while, traffic will be back again")
        self.checkTraffic(tunnel_name="Passthrough_LTE_ForHA")


    def getTunnelRealName(self, spsession, tunnel):
        ret = spsession.execute("show tunnel %s" % tunnel)
        name = re.findall("%s\((.*\))" % tunnel, ret)[0].split(")")[0]
        return name

    def createOverlay(self, overlay_data):
        self.ol_id = self.gmsrest.addOverlay(overlay_data)
        time.sleep(10)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)

    def restoreLabels(self):
        for num, sess in enumerate(self.spsessions):
            cmds = [x for x in self.sps[num]['init_script'].split('\r\n') if "label" in x]
            list(map(lambda x: sess.execute(x), cmds))
            sess.execute('write memory')

    def init(self):
        self.tg_names = ["autovls-tgb", "autovls-tga"]
        self.tgs = []
        if len(self.tg_names) > 0:
            self.tgs = createSpecificTgInfos(self.tg_names, 'full')
            self.step.genStep(
                "2. From the GMS, navigate to the ECVA deployment page and configure ECVA as the HA Pair.")

        self.restoreLabels()
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.gmsrest.renameInterfaceLabels()

        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)

        self.a_ne = [x for x in appliances if x['hostName'].endswith('a')][0]['id']
        self.b_ne = [x for x in appliances if x['hostName'].endswith('b')][0]['id']
        self.c_ne = [x for x in appliances if x['hostName'].endswith('c')][0]['id']

        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.a_ne, {"overlaySettings": {"ipsecUdpPort": "12020"}})
        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.b_ne, {"overlaySettings": {"ipsecUdpPort": "12030"}})
        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.c_ne, {"overlaySettings": {"ipsecUdpPort": "12040"}})
        a_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.a_ne)
        b_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.b_ne)
        c_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.c_ne)

        self.orig_deploymentjson_a = copy.deepcopy(a_deployment)
        self.orig_deploymentjson_b = copy.deepcopy(b_deployment)
        self.orig_deploymentjson_c = copy.deepcopy(c_deployment)

        self.configNetworkWan1OnECVA(state="connect", host_name="autovls-ecvb")

        self.spsessions[1].execute("system router rtr3 create interface wan1 wan")
        self.spsessions[1].execute("system router rtr3 dhcp vlan 0 inbound-max-bw 0")
        self.spsessions[1].execute("system router rtr3 dhcp vlan 0 outbound-max-bw 4000")
        self.spsessions[1].execute("system router rtr3 dhcp vlan 0 security-mode 3")
        self.spsessions[1].execute("system router rtr3 dhcp vlan 0 label 3")
        self.spsessions[1].execute("wr m")

        self.checkRestoreWan1(self.spsessions[1])

        self.spsessions[2].execute("no system router rtr3")
        self.spsessions[2].execute("no system router rtr4")
        self.spsessions[2].execute("wr m")

        time.sleep(120)
        self.createHAgroup(appliance1='autovls-ecvb', appliance2='autovls-ecvc', haint1="wan2", haint2="wan2")

        self.step.genStep("Config Overlay Manager Settings  tunnel to ipsec_udp")
        manager_data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        manager_data['settings']['1']['mode'] = "ipsec_udp"
        manager_data['settings']['2']['mode'] = "ipsec_udp"
        manager_data['settings']['3']['mode'] = "ipsec_udp"
        ret = postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, manager_data)

        time.sleep(2)
        self.tCli = TunnelsCli()
        self.vlan = 0
        self.bonding_policy = "1"
        self.ol_name = "ol_yotan"

        self.spsessions[1].execute(("interface lan0 vrrp 10 ip " + lab_credentials.get('ip_1420')))
        self.spsessions[1].execute("interface lan0 vrrp 10 priority 128")
        self.spsessions[2].execute(("interface lan0 vrrp 10 ip " + lab_credentials.get('ip_1420')))
        self.spsessions[2].execute("interface lan0 vrrp 10 priority 130")

    def restoreInterfaces(self, spsessions, sps):
        """
        Restore interfaces on both appliances with init config
        spsessions: sessions for both appliances
        sp: nodes info for both appliances
        """
        for i,spsession in enumerate(spsessions):
            cmds = [x for x in sps[i]['init_script'].split('\r\n') if 'system router' in x or 'system routing' in x]
            list(map(lambda x: spsession.execute('no system router rtr%s' % x), list(range(1,5))))
            list(map(lambda x: spsession.execute(x,timeout=300), cmds))
            spsession.execute('write memory')

        self.spsessions[1].execute(("no system router rtr2 ip " + lab_credentials.get('ip_1416') + " label"))
        self.spsessions[1].execute("system router rtr3 dhcp vlan 0 label 2")
        self.spsessions[2].execute(("system router rtr2 ip " + lab_credentials.get('ip_1434') + " label 1"))
        self.spsessions[2].execute(("no system router rtr4 ip " + lab_credentials.get('ip_1439') + " label"))

        time.sleep(60)

    def checkTraffic(self, tunnel_name=""):
        self.step.genInfo(("Verify flow with " + lab_credentials.get('ip_2857') + " and %s") % self.tgs[1]["mgmt_addr"])
        for i in range(30):
            flow_data = self.getFlowDetailRestByIPs(ips=[(lab_credentials.get('ip_2857')), self.tgs[1]["mgmt_addr"]])
            if len(flow_data) > 0:
                json_data = flow_data['General']['Route']
                self.step.genInfo(json_data)
                if "Tx Action" in list(json_data.keys()) and tunnel_name in json_data["Tx Action"]:
                    break
            else:
                time.sleep(10)
        assert_true(i < 20, "ol_yotan is not in TX Action")

    def getFlowDetailRestByIPs(self, ips=[]):
        # Get flow details via Rest URL.
        # Return: a dict, flow details
        flows=[]
        flows = [x for x in applianceGetBySp(RestURL.FLOWS, sp=self.sps[1])['flows'] if sorted([str(x[9]), str(x[16])]) == sorted(ips)]
        details = {}
        for flow in flows:
            raw_info = applianceGetBySp(RestURL.FLOW_DETAILS2 % (flow[0], flow[1]), self.sps[1])
            for info in raw_info:
                for tab in list(info.keys()):
                    tab = str(tab).strip()
                    details[tab] = {}
                    for sec in list(info[tab].keys()):
                        sec = str(sec).strip()
                        details[tab][sec] = {}
                        for dtl in info[tab][sec]:
                            for key in list(dtl.keys()):
                                details[tab][sec][str(key).strip()] = ' '.join(
                                    str(dtl[key]).replace('<br>', ' ').split())
        self.step.genInfo("Flow Detail Rest info: %s" % details)
        return details

    def tearDown_Case(self):
        self.configNetworkWan1OnECVA(state="disconnect", host_name="autovls-ecvb")
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        time.sleep(20)
        appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deploymentjson_a, self.sps[0])
        appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deploymentjson_b, self.sps[1])
        time.sleep(30)
        appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deploymentjson_c, self.sps[2])
        time.sleep(30)
        postGmsRestSession(GmsRestURL.HAGROUPS, {})
        for i in range(200):
            not_completed = False
            # {"pendingSitesCount":3,"doneSitesCount":2,"doneTime":1557468830077}
            data = getGmsRestSession("orchestration/progress")
            for item in data:
                if item["status"] != "COMPLETED":
                    self.step.genInfo("Waiting gms syn data to appliance.")
                    not_completed = True
                    break
            if not not_completed:
                break
            else:
                time.sleep(20)
        self.gmsrest.renameInterfaceLabels()
        self.tgs[0]["tgsess"].execute(("ip route del %s/32 via " + lab_credentials.get('ip_1420') + " dev eth1") % self.tgs[1]["mgmt_addr"])
        self.tgs[0]["tgsess"].execute(("ip route add " + lab_credentials.get('ip_2180') + "/24 dev eth0"))
        self.tgs[0]["tgsess"].execute("killall iperf")
        self.tgs[1]["tgsess"].execute("killall iperf")
