import lab_credentials
import pytest
from api.common.cli_dependency import *
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *
import UpgradeAppliance
import appliancehelper
from testsuites.system.common.system_helpers import ChangeApplianceModeHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_vlan_scalability,
    pytest.mark.networking_vlan_scalability,
    pytest.mark.test_vlan_interoperability_gms_vxoa,
    pytest.mark.skip()
]
class TestVlanInteroperabilityGmsVxoa(SystemVxoaVLANScalabilityTemp, ChangeApplianceModeHelpers, TestCase):
    """
    VXOA-49538: Interoperability testing with different GMS versions and different VXOA versions
    author: ytan
    Disable this because this test case will affect later cases. Need to make changes for stable
    """
    def test_vlan_interoperability_gms_vxoa(self):
        self.systemVxoaVLANScalabilityTemp()

    def systemVxoaVLANScalabilityTemp(self):
        self.step.genStep('1. Perform VLAN scalability tests as in Test ID: vlan_038 and vlan_039')
        self.step.genStep('2. Save the configurations of appliances and upgrade the GMS version with 8.5.1.')
        #this is no neccessary since appliance configuration is nothing about gms
        # self.step.genStep('3. Upgrade the appliance version from 8.1.9.2. to 8.1.9.3.')
        previous_version = self.__getPreviousVersion()
        self.tb = GmsTestGlobals.getTestbed().name
        UpgradeAppliance.main(['', '-t', self.tb, '-b', previous_version])
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.convertToBridge()

        self.configureSubInterfaceFromAppliance(self.a_deployment, interface_name="wan0", num=100, start=131, appliance_name="spa")
        self.reboot_appliance(self.spsessions[0], force=True)
        self.b_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.configureSubInterfaceFromApplianceBridge(self.b_deployment, interface_name="bvi0", num=32, start=1, appliance_name="spb")

        self.configureVLANOnTGWanEM(self.tgs[0]["tgsess"], num=100, start=131, interface_name="eth2", target="tg")
        self.configureVLANOnTGWanEM(self.wanemsession, num=32, start=1, interface_name="eth2")
        self.vrs = createSpecificVRInfo(["autovls-vr1"])
        self.configVLANOnVR(self.vrs[0]['vr_sess'], num=100, start=131, interface_name="GigabitEthernet3")

        location = "http://hq-img-srv/builds/latest/image-%s.img" % self.orig_version
        time.sleep(10)
        self.spsessions[0] = ApplianceSession(self.sps[0])
        self.__update_image_cli(location)

        self.__reboot_appliance()
        list(map(lambda x: x.close(), [self.spsessions[0], self.spsessions[1]]))

        try:
            self.spsessions = [ApplianceSession(x) for x in [self.sps[0], self.sps[1]]]
        except Exception as e:
            self.step.genInfo("Login appliance error: %s, wait for 200 seconds to retry." % e.message)
            time.sleep(200)
            self.spsessions = [ApplianceSession(x) for x in [self.sps[0], self.sps[1]]]

        #Change ip address of eth1 bececause ecvc changed to bridge mode
        self.tb_para["tgb-eth1"] = (lab_credentials.get('ip_1418'))

        self.step.genStep("2. Create multiple BIOs to match the LAN traffic and WAN links and bonding policies.")
        self.index =  [random.randint(5, 15),random.randint(16, 25),random.randint(26, 36)]
        self.step.genInfo("Will try with %s" % str(self.index))
        self.configVR(self.vrs[0]['vr_sess'])
        self.configWanEm()
        for spsession in self.spsessions:
            self.deleteAcl(spsession)
        for i in self.index:
            self.acl_name = "acl_yotan%d" % i
            self.ol_name = "ol_yotan%d" % i
            vlan_id = i + 131
            for spsession in self.spsessions:
                spsession.execute("no access-list %s" % self.acl_name)
                spsession.execute("access-list %s 10 permit matchstr either_ip:10.21.%d.20/32" % (self.acl_name, vlan_id))

            overlay_data = {"name": self.ol_name, "topology": {"topologyType": 1, "hubs": [], "useRegions": False},
                            "match": {"acl": self.acl_name},
                            "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
                            "wanPorts": {"primary": [str(i)], "backup": []},
                            "bondingPolicy": self.bonding_policy,
                            "useBackupOnBrownout": False, "trafficClass": "1",
                            "tunnelUsagePolicy": {},
                            "boostTraffic": False, "overlayFallbackOption": "3", "lanDscp": "trust-lan",
                            "wanDscp": "be",
                            "internetPolicy": {"policyList": ["backhaul_via_overlay"],
                                               "localBreakout": {"backup": [], "primary": []}}}

            self.createOverlay(overlay_data)

        self.step.genStep("Verify %d tunnels are applied by overlay on spa." % (len(self.index) * 2))
        self.tCli.verifyTunnelsUpCount(self.spsessions[0], max_tun=len(self.index) * 2, loops=50, interval=20)

        self.step.genStep("3. Initiate interested traffic from TGA to TGB matching the overlay (and underlay tunnels).")
        for i in self.index:
            vlan_id = i + 131
            #ip route add <redacted-ip>/32 via <redacted-ip> dev eth2.212
            self.tgs[0]["tgsess"].execute("ip route add %s/32 via 10.21.%d.10 dev eth2.%d" % (self.tb_para["tgb-eth1"], vlan_id, vlan_id))
            self.checkTraffic(i)
            self.tgs[0]["tgsess"].execute("ip route del %s/32 via 10.21.%d.10 dev eth2.%d" % (self.tb_para["tgb-eth1"], vlan_id, vlan_id))

        for i in self.index:
            self.acl_name = "acl_yotan%d" % i
            for spsession in self.spsessions:
                spsession.execute("no access-list %s" % self.acl_name)

    def __update_image_cli(self, location):
        retVal = 0
        # image boot next
        for i in [0,1]:
            self.spsessions[i].execute('boot system next')
            cliCmd = 'image install {}'.format(location)
            cliRet = self.spsessions[i].execute(cliCmd)
            # check if the image "in progress"
            if "in progress" in cliRet:
                self.step.genStep('Download and Install in progress')
        time.sleep(5)

        self.step.genStep('Wait 15 seconds to check if download is happening')
        time.sleep(5)
        # Fixme, test should stop if no Download is detected as if image name is wrong
        cnt = 0
        while cnt < 20:
            cliRet = self.spsessions[1].execute('show image status')
            cnt += 1
            if '100%' in cliRet:
                if cnt > 0:
                    self.step.genStep('Download done')
                    retVal += 1
                break
            else:
                self.step.genStep('Download status check attempt {0}'.format(cnt))
            time.sleep(10)
        time.sleep(20)

        return retVal

    def __reboot_appliance(self):
        # reboot
        for i in [0, 1]:
            try:
                self.spsessions[i].execute('wr m')
                self.spsessions[i].execute('reboot noconfirm')
            except Exception as e:
                self.step.genInfo("Warning: %s" % e.message)
            finally:
                pass

        session.waitForAppliancesToReboot([self.spsessions[0], self.spsessions[1]])
        time.sleep(150)

    def configWanEm(self):
        for i in self.index:
            vlan_id = i - 5 + 130
            self.wanemsession.execute(("ip route add 10.21.%d.10 via " + lab_credentials.get('ip_1404') + " dev eth1") % vlan_id)

    def unConfigWanEm(self):
        for i in self.index:
            vlan_id = i - 5 + 130
            self.wanemsession.execute(("no ip route add 10.21.%d.10 via " + lab_credentials.get('ip_1404') + " dev eth1") % vlan_id)

    def __getPreviousVersion(self):
        version_array = self.orig_version.split("_")[0].split(".")
        if int(version_array[3]) >= 1:
            version_array[3] = str(int(version_array[3]) - 1)
            return ".".join(version_array[:4])
        elif int(version_array[2]) >= 1:
            version_array[2] = str(int(version_array[2]) - 1)
            return ".".join(version_array[:3])
        else:
            version_array[1] = str(int(version_array[1]) - 1)
            version_array[2] = "9"
            return ".".join(version_array[:3])

    def checkTraffic(self, index):
        self.step.genInfo("Run command ping 10.21.%d.20 " % (131 + index))
        self.tgs[1]["tgsess"].execute("nohup ping 10.21.%d.20 &" % (131 + index))
        self.step.genInfo("Verify flow with %s and 10.21.%d.20" % (self.tb_para["tgb-eth1"], (131 + index)))
        find = False
        check_value = "ol_yotan%d" % index
        for i in range(10):
            flow_data = self.getFlowDetailRestByIPs(col=17, val='0', ips=[self.tb_para["tgb-eth1"], "10.21.%d.20" % (131 + index)])
            if len(flow_data) > 0:
                find = False
                for json_data in flow_data:
                    json_data = json_data['General']['Route']
                    self.step.genInfo(json_data)
                    if "Rx Action" in list(json_data.keys()) and check_value in json_data["Rx Action"]:
                        find = True
                        break
            if find:
                break
            else:
                self.spsessions[0].execute("show active-flows")
                time.sleep(10)
        assert_true(i < 9, "ol_yotan%d is not in TX Action" % index)
        self.tgs[1]["tgsess"].execute("killall -9 ping")

    def createOverlay(self, overlay_data):
        self.ol_id = self.gmsrest.addOverlay(overlay_data)
        time.sleep(10)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)

    def getFlowDetailRestByIPs(self, col=17, val='2401', ips=[], other_app='no'):
        # Get flow details via Rest URL.
        # col: column number
        # val: matched value
        # Return: a dict, flow details
        flows_get = []
        if len(ips) == 0:
            flows = [x for x in applianceGet(RestURL.FLOWS, other_app)['flows'] if val.lower() in str(x[col]).lower()]
        else:
            flows = [x for x in applianceGet(RestURL.FLOWS, other_app)['flows'] if val.lower() in str(x[col]).lower() and sorted([str(x[9]), str(x[16])]) == sorted(ips)]
        details = {}
        for flow in flows:
            details = {}
            raw_info = applianceGet(RestURL.FLOW_DETAILS2 % (flow[0], flow[1]), other_app)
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
            flows_get.append(details)
        return flows_get

    def init(self):
        self.tg_names = ["autovls-tga", "autovls-tgb"]
        self.tgs = []
        if len(self.tg_names) > 0:
            self.tgs = createSpecificTgInfos(self.tg_names, 'full')
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.a_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.b_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.orig_deploymentjson_c = copy.deepcopy(self.b_deployment)
        self.orig_deploymentjson_a = copy.deepcopy(self.a_deployment)
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.addInterfaceLabels()
        self.wanemsession = createWanemCliSession()
        self.vrs = createSpecificVRInfo(["autovls-vr1"])
        self.lan_labels = self.gmsrest.getLANLabels()
        self.wan_labels = self.gmsrest.getWANLabels()
        self.tCli = TunnelsCli()
        self.vlan = 0
        self.bonding_policy = "1"
        self.ol_name = "ol_yotan"

        self.orig_version = getApplianceVersion(self.spsessions[0], 'full')
        # self.orig_version = "<redacted-ip>_75002"

    def convertToBridge(self):
        self.step.genStep("0. Change spc to bridge mode before testing")
        self.changeApplianceTo(spsession=self.spsessions[1], tgsession=self.tgs[1]['tgsess'], dest_mode="bridge")
        session.waitForAppliancesToReboot([self.spsessions[1]])
        self.step.genStep("Wait 30 seconds to reboot spc")
        time.sleep(30)
        self.step.genStep("Regain appliance session")
        self.spsessions[1].close()
        self.spsessions[1] = ApplianceSession(self.sps[1])

        self.sys_mode = getSystemMode(self.spsessions[1])
        assert_true(self.sys_mode == 'bridge', 'Switch to bridge failed')

    def configureVLANOnTGWanEM(self, session, num=50, start=131, interface_name="eth1", target="wanem"):
        self.removeAllVlansOnInterface(session, interface_name=interface_name)
        for i in range(start, start+num):
            if target == "wanem":
                ip = 1
            else:
                ip = 20
            session.execute("ip link add link %s name %s.%d type vlan id %d" % (interface_name, interface_name, i, i))
            session.execute(("ifconfig %s.%d 10.21.%d.%d netmask 255.255.255.0") % (interface_name, i, i, ip))

    def reboot(self):
        self.spsessions[0].execute("wr m")
        self.spsessions[0].execute("reboot noconfirm")
        session.waitForAppliancesToReboot([self.spsessions[0]])
        self.step.genStep("Wait 50 seconds to reboot spa" )
        time.sleep(50)
        self.step.genStep("Regain appliance session")
        self.spsessions[0].close()
        self.spsessions[0] = ApplianceSession(self.sps[0])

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
        for i in range(6, 106):
            set_labels["wan"][str(i)]={"name": "MPLS" + str(i-6), "active": True, "topology": 0 }
        postGmsRestSession(GmsRestURL.GMS_INTERFACELABELS, set_labels)
        self.gmsrest.pushLabels()

    def configVR(self, session):
        session.execute("configure terminal")
        for vlan in self.index:
            vlan_ip = vlan - 5
            self.step.genInfo(("Execute on VR1: ip route 10.21.%d.0 255.255.255.0 " + lab_credentials.get('ip_1402')) % vlan_ip)
            session.execute(("ip route 10.21.%d.0 255.255.255.0 " + lab_credentials.get('ip_1402')) % vlan_ip)
        session.execute("end")
        session.execute("write")

    def unConfigVR(self, session):
        session.execute("configure terminal")
        for vlan in self.index:
            vlan_ip = vlan - 5
            self.step.genInfo(("Execute on VR1: no ip route 10.21.%d.0 255.255.255.0 " + lab_credentials.get('ip_1402')) % vlan_ip)
            session.execute(("no ip route 10.21.%d.0 255.255.255.0 " + lab_credentials.get('ip_1402')) % vlan_ip)
        session.execute("end")
        session.execute("write")

    def configureSubInterfaceFromAppliance(self, json_data, interface_name="wan0", num=100, start=131, appliance_name="spc"):
        will_removed = []
        for mIf in json_data['modeIfs']:
            if mIf['ifName'] == interface_name:
                mIf["applianceIPs"][0]["label"] = self.wan_labels[self.drive_data['wan_labels'][0]]
                for i in range(start, start + num):
                    vlan_ip = "10.21.%d.10" % i
                    vlan_id = str(i)
                    if appliance_name == "spa":
                        vlan_next = "10.21.%d.254" % i
                    else:
                        vlan_next = "10.21.%d.1" % i
                    subInterface_data = {
                        "ip": vlan_ip,
                        "mask": "24",
                        "vlan": vlan_id,
                        "subif": None,
                        "wanNexthop": vlan_next if interface_name.startswith("wan") else "",
                        "wanSide": False if interface_name.startswith("lan") else True,
                        "lanSide": False if interface_name.startswith("wan") else True,
                        "dhcp": False,
                        "harden": 0,
                        "behindNAT": "none",
                        "label": self.wan_labels["MPLS" + str(i-start)],
                        "maxBW": {"outbound": "4000"}
                    }
                    mIf["applianceIPs"].append(subInterface_data)
            elif mIf['ifName'].startswith("lan"):
                if appliance_name == "spa":
                    will_removed.append(mIf)
                    # json_data['modeIfs'].remove(mIf)
                    json_data["sysConfig"]["inline"] = False
                else:
                    mIf["applianceIPs"][0]["label"] = self.lan_labels[self.drive_data['lan_labels'][0]]
        for item in will_removed:
            json_data['modeIfs'].remove(item)
        self.step.genInfo("Add total vlan number: %d" % num)
        self.step.genInfo(json.dumps(json_data))
        ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, self.sps[1] if appliance_name.startswith("spb") else self.sps[0])
        return ret

    def restoreTgNetwork(self):
        self.tgs[1]["tgsess"].execute("yes | cp -f /root/network_backup/inline/ifcfg* /etc/sysconfig/network-scripts/")
        self.tgs[1]["tgsess"].execute("service network restart")

    def tearDown_Case(self):
        UpgradeAppliance.main(['', '-t', self.tb, '-b', self.orig_version])
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.gmsrest.renameInterfaceLabels()
        self.step.genInfo("Wait for 200 seconds to synchronize")
        time.sleep(200)
        self.tgs[1]["tgsess"].execute("killall -9 ping")
        self.vrs = createSpecificVRInfo(["autovls-vr1"])
        self.unConfigVLANOnVR(self.vrs[0]['vr_sess'], num=100, start=131, interface_name="GigabitEthernet3")
        self.unConfigVR(self.vrs[0]['vr_sess'])
        self.removeAllVlansOnInterface(self.wanemsession, interface_name="eth2")
        self.removeAllVlansOnInterface(self.tgs[0]["tgsess"], interface_name="eth2")
        self.unConfigWanEm()




