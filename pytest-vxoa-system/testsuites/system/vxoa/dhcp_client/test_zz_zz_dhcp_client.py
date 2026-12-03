import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import datetime
import time

pytestmark = [
    pytest.mark.systemtest_dhcp,
    pytest.mark.systemtest_vxoa_ha,
    pytest.mark.test_dhcp_server_feature_interaction_with_appliance_configured_in_ha_mode
]
class TestDhcpClientFeatureInteractionWithApplianceConfiguredInHAMode(SystemVxoaDhcpClientTemp, TestCase):
    """
    vxoa- dhcp_client_29:Verify DHCP Server feature interaction with appliance configured in HA mode
    author: Roxanne
    testbed: offshore2, ha mode, vrrp
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.sps_name = ['a', 'c', 'b']
        self.sps = [ApMgmGlobals.getApplianceByIndex(x) for x in self.sps_name]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tgs = createSpecificTgInfos(["tga", "tgb"])
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.wanemsessions = [createWanemCliSession(), createWanemCliSession(1)]
        self.gms_rest = GmsRest()
        self.gms_rest.renameInterfaceLabels()
        self.tga_eth1 = self.tb_para["TG1_DPIP"]
        self.tgb_eth1 = self.tb_para["TG2_DPIP"]

        self.wm1_eth1 = self.tb_para["WANEM_DPIP1"]

        self.vxa_wan0 = self.tb_para["SP1_APPIP"]
        self.vxc_wan0 = self.tb_para["SP3_APPIP"]

    def restoreOverlay(self):
        self.step.genStep("Remove applied overlay and delete them.")
        self.gms_rest.removeApplyOverlay()
        self.gms_rest.delOverlays()

    def test_dhcp_server_feature_interaction_with_appliance_configured_in_ha_mode(self):
        self.configureHA()

        # self.setupDHCPServer(self.wanemsessions[0], self.vxa_wan0, self.tb_para['SP1_WAN0_PUBLICIP'])
        self.setupDHCPServer(self.wanemsessions[1], self.vxc_wan0)
        self.step.genStep("Enable DHCP for wan0")
        # self.enableDHCP(self.spsessions[0], self.sps[0], 'wan0')
        self.enableDHCP(self.spsessions[1], self.sps[1], 'wan0')

        # self.verifyDHCPClientProcessIsStarted(self.spsessions[0], "wan0", isStarted=True)
        self.verifyDHCPClientProcessIsStarted(self.spsessions[1], "wan0", isStarted=True)

        self.step.genStep("Verify IP allocation")
        # self.verifyIPAllocation(self.spsessions[0], 'wan0', self.vxa_wan0)
        self.verifyIPAllocation(self.spsessions[1], 'wan0', self.vxc_wan0)

        self.restoreOverlay()
        tmp_sess = list(self.spsessions)
        self.spsessions = [tmp_sess[2]]  # Only verify tunnel up count number on vxb
        self.applyOverlay('ha', {'primary': ['1'], 'backup': ['2']})
        self.spsessions = list(tmp_sess)

        self.step.genStep("Send flows from tga to tgb.")
        sendTrafficsOnPortsByTcpPerf(self.tgs[1], self.tgs[0], ['2401'], number=1)
        time.sleep(10)
        self.verifyFlow(status="before")
        # verify on vxb,"show tunnel to_OFFSHORE2-VXA_MPLS-MPLS", flow data increase

        self.step.genStep("Bring down the primary link, make the traffic go to the backup-ha link.")
        self.ifdownWanemEth1(True)
        self.step.genInfo("Sleep 30 seconds.")
        time.sleep(30)

        self.step.genStep("Send flows from tga to tgb.")
        sendTrafficsOnPortsByTcpPerf(self.tgs[1], self.tgs[0], ['2401'], number=1)

        self.verifyFlow(status="after")
        # verify on vxb,"show tunnel to_OFFSHORE2-VXA_MPLS-MPLS", flow data keep, go internet
        # flow will not reflect on vxc

    def setupDHCPServer(self, sess, ip_addr1):
        self.step.genStep("Setup DHCP server and start dhcpd service.")
        # offshore2 wanem2
        prefix1 = re.findall(r'.*\.', ip_addr1)[0]
        subnet1 = '%s0' % prefix1
        range1_from = '%s10' % prefix1
        range1_to = '%s100' % prefix1
        broadcast_address1 = '%s255' % prefix1
        router1 = '%s1' % prefix1

        configure_content = (
                "ddns-update-style interim;\n"
                "ignore client-updates;\n"
                "default-lease-time 100;\n"
                "max-lease-time 100;\n"
                "option subnet-mask 255.255.255.0;\n"                
                "subnet %s netmask 255.255.255.0 {\n"
                "range %s %s;\n"                
                "option broadcast-address %s;\n"
                "option routers %s;\n"              
                "}\n"

                % (
                    subnet1, range1_from, range1_to,
                    broadcast_address1, router1
                )
        )

        sess.execute("mv -f /etc/dhcp/dhcpd.conf /etc/dhcp/dhcpd.conf.bak")
        sess.execute("echo '%s' > /etc/dhcp/dhcpd.conf" % configure_content)

        self.step.genInfo(configure_content)
        sess.execute("service dhcpd restart")

    def applyOverlay(self, bonding_policy, wan_ports={'primary': ['1', '2'], 'backup': []}):
        bp = {'ha': '1', 'hq': '2', 'ht': '3', 'he': '4'}
        self.step.genStep("Add and apply overlay: bonding policy %s, wan ports: %s." % (bonding_policy, wan_ports))
        ol = {'name': "dhcp_test",
              'bondingPolicy': bp[bonding_policy],
              'wanPorts': wan_ports,
              'match': {
                  "overlayAcl": "{\"data\":{\"Overlay_dhcp_test\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        ol_id = self.gms_rest.addOverlay(ol)
        self.gms_rest.addApplyOverlays(overlayid=ol_id)
        self.verifyTunnelsUpCount(self.spsessions, 6)

    def restoreLabels(self):
        for num, sess in enumerate(self.spsessions):
            cmds = [x for x in self.sps[num]['init_script'].split('\r\n') if "label" in x]
            list(map(lambda x: sess.execute(x), cmds))
            sess.execute('write memory')

    def ifdownWanemEth1(self, ifdown=True):
        cmd = "if%s eth1" % ("down" if ifdown else "up")
        self.step.genStep("Execute cmd on wanem: %s." % cmd)
        self.wanemsessions[0].execute(cmd)

    def configureHA(self):
        self.step.genStep('Configure HA')
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        a_ne = [x for x in appliances if x['hostName'].endswith('A')][0]['id']
        b_ne = [x for x in appliances if x['hostName'].endswith('B')][0]['id']
        c_ne = [x for x in appliances if x['hostName'].endswith('C')][0]['id']

        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % a_ne, {"overlaySettings": {"ipsecUdpPort": "10003"}})
        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % c_ne, {"overlaySettings": {"ipsecUdpPort": "10004"}})
        a_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % a_ne)
        b_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % b_ne)
        c_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % c_ne)
        a_deployment['sysConfig']['haIf'] = 'wan1'
        c_deployment['sysConfig']['haIf'] = 'wan1'
        a_deployment['modeIfs'][1]['applianceIPs'][0]["behindNAT"] = 'auto'
        if 'brifs' in list(b_deployment['modeIfs'][0]['applianceIPs'][0].keys()):
            b_deployment['modeIfs'][0]['applianceIPs'][0]['brifs']['wan0']["behindNAT"] = 'auto'
        else:
            b_deployment['modeIfs'][1]['applianceIPs'][0]["behindNAT"] = 'auto'

        a_deployment['modeIfs'].append({"devNum": "rtr3", "ifName": "wan1", "applianceIPs": [
            {"ip": self.tb_para['vxa1-wan1-ip'], "mask": 30, "wanNexthop": self.tb_para['vxc1-lan1-ip'], "dhcp": False,
             "lanSide": False, "wanSide": True, "label": "", "harden": 0, "behindNAT": "none",
             "maxBW": {"outbound": "50000", "inbound": ""}, "haif": True, "vlan": 100}], "side": "wan"})
        a_deployment['modeIfs'].append({"devNum": "rtr4", "ifName": "wan1", "applianceIPs": [
            {"ip": self.tb_para['vxa1-lan1-ip'], "mask": 30, "wanNexthop": "", "dhcp": False, "lanSide": True,
             "wanSide": False, "label": "", "harden": 0, "behindNAT": "none", "maxBW": {}, "haif": True,
             "vlan": 101}], "side": "lan"})
        c_deployment['modeIfs'].append({"devNum": "rtr3", "ifName": "wan1", "applianceIPs": [
            {"ip": self.tb_para['vxc1-wan1-ip'], "mask": 30, "wanNexthop": self.tb_para['vxa1-lan1-ip'], "dhcp": False,
             "lanSide": False, "wanSide": True, "label": "", "harden": 0, "behindNAT": "none",
             "maxBW": {"outbound": "50000", "inbound": ""}, "haif": True, "vlan": 101}], "side": "wan"})
        c_deployment['modeIfs'].append({"devNum": "rtr4", "ifName": "wan1", "applianceIPs": [
            {"ip": self.tb_para['vxc1-lan1-ip'], "mask": 30, "wanNexthop": "", "dhcp": False, "lanSide": True,
             "wanSide": False, "label": "", "harden": 0, "behindNAT": "none", "maxBW": {}, "haif": True,
             "vlan": 100}], "side": "lan"})
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % a_ne, a_deployment)
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % b_ne, b_deployment)
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % c_ne, c_deployment)
        postGmsRestSession(GmsRestURL.HAGROUPS, {
            "0": {"appliances": [{"nePk": a_ne, "haIf": "wan1"}, {"nePk": c_ne, "haIf": "wan1"}],
                  "subnet": self.tb_para['ha_subnet']}})

        self.step.genInfo("Sleep 60 seconds.")
        time.sleep(60)

        self.step.genInfo("Modify label on deployment for HA deployment")
        self.spsessions[0].execute("no cli session paging enable")
        output = self.spsessions[0].execute("show running-config")
        interface = \
            [x for x in output.split('\r\n') if x.strip().startswith('system router rtr') and x.strip().endswith('create interface wan1 wan')][0].split()[2]
        self.spsessions[0].execute(("system router %s ip " + lab_credentials.get('ip_0871') + " label 2") % interface)
        self.spsessions[1].execute("no cli session paging enable")
        output = self.spsessions[1].execute("show running-config")
        interface = \
            [x for x in output.split('\r\n') if x.strip().startswith('system router rtr') and x.strip().endswith('create interface wan1 wan')][0].split()[2]
        self.spsessions[1].execute(("system router %s ip " + lab_credentials.get('ip_0873') + " label 1") % interface)

        self.step.genStep("Config Overlay Manager Settings  tunnel to ipsec_udp")
        manager_data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        manager_data['settings']['1']['mode'] = "ipsec_udp"
        manager_data['settings']['2']['mode'] = "ipsec_udp"
        manager_data['settings']['3']['mode'] = "ipsec_udp"
        ret = postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, manager_data)

        self.restoreLabels()
        self.__configurePublic()
        self.__configureTG()

    def __configurePublic(self):
        wan0_ips = [self.tb_para['SP1_APPIP'], self.tb_para['SP2_APPIP']]
        wan0_pips = [self.tb_para['SP1_WAN0_PUBLICIP'], self.tb_para['SP2_WAN0_PUBLICIP']]
        for i, app in enumerate([0, 2]):
            self.sys_mode = getSystemMode(self.spsessions[app])
            if self.sys_mode == 'router-inline':
                dev = 'wan0'
            elif self.sys_mode == 'bridge':
                dev = 'bvi0'
            configure_content = (
                    '{\n'
                    '"cache": {\n'
                    '    "%s": {\n'
                    '        "localIpAddress": "%s",\n'
                    '        "publicIpAddress": "%s"\n'
                    '            }\n'
                    '        }\n'
                    '}\n'
                    % (dev, wan0_ips[i], wan0_pips[i])
            )
            applianceCliToShell(self.spsessions[app])
            self.spsessions[app].execute("echo '%s' > /var/opt/tms/.public_ips" % configure_content)
            applianceShellToCli(self.spsessions[app])

    def __configureTG(self):
        self.step.genInfo("Change network on tg")
        if self.sys_mode == 'router-inline':
            dest_mode = 'inline'
        else:
            dest_mode = 'bridge'
        self.tgs[1]['tgsess'].execute(
            "yes | cp -rf /root/network_backup/%s/*eth* /etc/sysconfig/network-scripts/" % dest_mode)
        self.tgs[1]['tgsess'].execute("service network restart")

    def removeHA(self):
        a_deployment = {
          "sysConfig": {
            "mode": "router",
            "bonding": False,
            "tenG": False,
            "maxBW": "4000",
            "maxInBWEnabled": False,
            "maxInBW": "",
            "useMgmt0": False,
            "propagateLinkDown": False,
            "singleBridge": False,
            "inline": True,
            "license": {
              "ecMini": False,
              "ecPlus": False,
              "ecBoost": False,
              "ecBoostBW": 0
            }
          },
          "modeIfs": [
            {
              "devNum": "rtr1",
              "ifName": "lan0",
              "ifSide": "lan",
              "applianceIPs": [
                {
                  "ip": (lab_credentials.get('ip_0860')),
                  "mask": "24",
                  "subif": None,
                  "wanNexthop": "",
                  "wanSide": False,
                  "lanSide": True,
                  "dhcp": False,
                  "harden": 0,
                  "behindNAT": "none",
                  "label": "4",
                  "maxBW": {},
                  "zone": 0,
                  "comment": ""
                }
              ]
            },
            {
              "devNum": "rtr2",
              "ifName": "wan0",
              "ifSide": "wan",
              "applianceIPs": [
                {
                  "ip": (lab_credentials.get('ip_0865')),
                  "mask": "24",
                  "subif": None,
                  "wanNexthop": (lab_credentials.get('ip_0864')),
                  "wanSide": True,
                  "lanSide": False,
                  "dhcp": False,
                  "harden": 0,
                  "behindNAT": "auto",
                  "label": "1",
                  "maxBW": {
                    "outbound": "50000"
                  },
                  "zone": 0,
                  "comment": ""
                }
              ]
            }
          ],
          "dpRoutes": []
        }
        c_deployment = {
          "sysConfig": {
            "mode": "router",
            "bonding": False,
            "tenG": False,
            "maxBW": "4000",
            "maxInBWEnabled": False,
            "maxInBW": "",
            "useMgmt0": False,
            "propagateLinkDown": False,
            "singleBridge": False,
            "inline": True
          },
          "modeIfs": [
            {
              "devNum": "rtr1",
              "ifName": "lan0",
              "ifSide": "lan",
              "applianceIPs": [
                {
                  "ip": (lab_credentials.get('ip_0861')),
                  "mask": "24",
                  "subif": None,
                  "wanNexthop": "",
                  "wanSide": False,
                  "lanSide": True,
                  "dhcp": False,
                  "harden": 0,
                  "behindNAT": "none",
                  "label": "4",
                  "maxBW": {},
                  "zone": 0,
                  "comment": ""
                }
              ]
            },
            {
              "devNum": "rtr2",
              "ifName": "wan0",
              "ifSide": "wan",
              "applianceIPs": [
                {
                  "ip": (lab_credentials.get('ip_0876')),
                  "mask": "24",
                  "subif": None,
                  "wanNexthop": (lab_credentials.get('ip_0875')),
                  "wanSide": True,
                  "lanSide": False,
                  "dhcp": False,
                  "harden": 0,
                  "behindNAT": "none",
                  "label": "2",
                  "maxBW": {
                    "outbound": "50000"
                  },
                  "zone": 0,
                  "comment": ""
                }
              ]
            }
          ]
        }
        self.step.genStep('Unconfigure HA')
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        a_ne = [x for x in appliances if x['hostName'].endswith('A')][0]['id']
        c_ne = [x for x in appliances if x['hostName'].endswith('C')][0]['id']

        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % a_ne, a_deployment)
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % c_ne, c_deployment)
        postGmsRestSession(GmsRestURL.HAGROUPS, {})

        self.step.genInfo("Sleep 60 seconds.")
        time.sleep(60)

        self.step.genInfo("Verify inbound port forwarding rules gone after HA deployment unconfigured")
        self.spsessions[0].execute("no cli session paging enable")
        output = self.spsessions[0].execute("show system dnat-rules")
        assert_false((lab_credentials.get('ip_0865') + "/32") in output)

    def verifyFlow(self, status="before"):
        tunnel_mpls = "to_%s_MPLS-MPLS" % self.sps[0]['name'].upper()
        response1 = self.spsessions[2].execute("show tunnel %s" % tunnel_mpls)
        state = re.findall(r'Oper: (.*)', response1)[0].strip()
        wan_rx_pkts1 = int(re.findall(r'WAN Rx Bytes: (.*)', response1)[0].strip())
        time.sleep(5)
        response2 = self.spsessions[2].execute("show tunnel %s" % tunnel_mpls)
        wan_rx_pkts2 = int(re.findall(r'WAN Rx Bytes: (.*)', response2)[0].strip())
        if status == "before":
            assert_true("Up" in state)
            assert_true(wan_rx_pkts2 - wan_rx_pkts1 > 0)
        else:
            assert_true("Down" in state)
            assert_true(wan_rx_pkts2 - wan_rx_pkts1 == 0)

    def restoreVlanOnWanemandTGs(self):
        self.step.genStep("Delete WAN sub-interfaces with VLANs on WANEM1.")
        self.wanemsessions[0].execute("vconfig rem eth2 10")
        self.wanemsessions[1].execute("vconfig rem eth2 11")
        self.tgs[1]["tgsess"].execute("vconfig rem eth1 21")
        self.tgs[1]["tgsess"].execute("vconfig rem eth1 22")

    def restore(self):
        abortSendTrafficsByTcpPerf(self.tgs[1], self.tgs[0])
        self.ifdownWanemEth1(False)
        self.stopDHCPServer(self.wanemsessions[1])
        self.restoreOverlay()
        self.removeHA()
        self.restoreVlanOnWanemandTGs()



    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            self.restore()
            clearAllTgInfos(self.tgs)
            list(map(lambda x: x.execute("write memory"), self.spsessions))
            list(map(lambda x: x.close(), self.spsessions))
            list(map(lambda x: x.close(), self.wanemsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)