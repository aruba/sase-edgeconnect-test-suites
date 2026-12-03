import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_ha,
    pytest.mark.ha_overlay_tunnel_common,
    pytest.mark.ha_overlay_tunnel_mini,
    pytest.mark.TestAAHAHASetup
]
class TestAAHAHASetup(SystemHAVXOAOverlayTemp, TestCase):
    """
    VXOA-31243: Configure HA between two appliances using following configuration
    author: ytan
    """
    def init(self):
        pass

    def test_AAHAHASetup(self):
        self.step.genStep('Configure HA')
        self.startOverlayManager()
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        a_ne = [x for x in appliances if x['hostName'].endswith('A')][0]['id']
        b_ne = [x for x in appliances if x['hostName'].endswith('B')][0]['id']
        c_ne = [x for x in appliances if x['hostName'].endswith('C')][0]['id']
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']

        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % a_ne, {"overlaySettings": {"ipsecUdpPort": "12030"}})
        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % b_ne, {"overlaySettings": {"ipsecUdpPort": "12040"}})
        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % c_ne, {"overlaySettings": {"ipsecUdpPort": "12050"}})
        a_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % a_ne)
        b_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % b_ne)
        c_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % c_ne)
        a_deployment['sysConfig']['haIf'] = 'wan1'
        c_deployment['sysConfig']['haIf'] = 'wan1'

        #Changing AUTO NAT Mode to static IP for VXA SP1_WAN0_PUBLICIP (<redacted-ip>) & VXB SP2_WAN0_PUBLICIP (<redacted-ip>)

        a_deployment['modeIfs'][1]['applianceIPs'][0]["behindNAT"] = self.tb_para['SP1_WAN0_PUBLICIP']

        if 'brifs' in list(b_deployment['modeIfs'][0]['applianceIPs'][0].keys()):
            b_deployment['modeIfs'][0]['applianceIPs'][0]['brifs']['wan0']["behindNAT"] =self.tb_para['SP2_WAN0_PUBLICIP']
        else:
            b_deployment['modeIfs'][1]['applianceIPs'][0]["behindNAT"] = self.tb_para['SP2_WAN0_PUBLICIP']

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

        time.sleep(20)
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
        if manager_data['settings'] == None:
            self.step.genStep("Config Overlay Manager Settings  tunnel to ipsec_udp")
            manager_data['enable'] = False
            manager_data['overwriteExistingTunnels'] = True
            manager_data['tunnelMode'] = "ipsec"
            manager_data['settings'] = {}
            setting = {
                "jitter": 0,
                "autoMtu": True,
                "dpdDelay": 300,
                "udpFlows": 256,
                "pfsgroup": "14",
                "lifetime": 360,
                "ipsecAntiReplayWindow": "1024",
                "udpDestinationPort": 4163,
                "ikeAuthenticationAlgorithm": "sha1",
                "dpdRetry": 5,
                "latency": 0,
                "selectedFastfail": 1,
                "autoMaxBandwidthEnabled": True,
                "authenticationAlgorithm": "sha1",
                "idStr": "",
                "dhgroup": "14",
                "fastfailWaitRtt": 5,
                "lossVal": 0,
                "dscp": "be",
                "selectedFec": "disable",
                "pfs": True,
                "ikeEncryptionAlgorithm": "default",
                "fecMinRatio": 0,
                "idType": "address",
                "lifebytes": 0,
                "admin": "up",
                "encryptionAlgorithm": "",
                "fecMaxRatio": 10,
                "mtu": 1600,
                "exchangeMode": "main",
                "mode": "ipsec_udp",
                "ikeLifetime": 360,
                "retryCount": 30,
                "fastfailWaitBase": 150,
                "reorderWait": 100
            }
            for i in range(1, 4):
                manager_data['settings'][str(i)] = setting
            ret = postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, manager_data)
            manager_data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        manager_data['settings']['1']['mode'] = "ipsec_udp"
        manager_data['settings']['2']['mode'] = "ipsec_udp"
        manager_data['settings']['3']['mode'] = "ipsec_udp"
        ret = postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, manager_data)

        self.restoreLabels()
        self.__configurePublic()
        self.__configureTG()
        self.restoreVRRPPriority()

    def __configureTG(self):
        self.step.genInfo("Change network on tg")
        if self.sys_mode == 'router-inline':
            dest_mode = 'inline'
        else:
            dest_mode = 'bridge'
        self.tgs[1]['tgsess'].execute("yes | cp -rf /root/network_backup/%s/*eth* /etc/sysconfig/network-scripts/" % dest_mode)
        self.tgs[1]['tgsess'].execute("service network restart")

    def restoreLabels(self):
        for num, sess in enumerate(self.spsessions):
            cmds = [x for x in self.sps[num]['init_script'].split('\r\n') if "label" in x]
            list(map(lambda x: sess.execute(x), cmds))
            sess.execute('write memory')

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

