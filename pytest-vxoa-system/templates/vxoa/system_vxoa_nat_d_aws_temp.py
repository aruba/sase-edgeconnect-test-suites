from testsuites.system.common.system_helpers import FlowsHelpers, DhcpHelpers
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
from templates.vxoa.system_vxoa_aws_temp import SystemVxoaAwsTemp
import boto3

class SystemVxoaNatDAwsTemp(SystemVxoaVRFTemp, SystemVxoaAwsTemp):
    """
    Steps of this template:
    author: mchavda
    """

    # Overload the 'init' method to initialize or change variable
    def init(self):
        self.flow_count = 1
        self.flow_index = 0
        self.ol_id = None

    # Overload the 'after' method for some special cases
    def after(self):
        pass

    # Overload the 'before' method for some special cases
    def before(self):
        pass

    def setUp(self):
        self.vrf_init()
        self.spssession1 = boto3.session.Session(
            aws_access_key_id=self.drive_data['access_key'][0],
            aws_secret_access_key=self.drive_data['secret_key'][0],
            region_name=self.drive_data['region_name'][0])

        self.spssession2 = boto3.session.Session(
            aws_access_key_id=self.drive_data['access_key'][0],
            aws_secret_access_key=self.drive_data['secret_key'][0],
            region_name=self.drive_data['region_name'][1])

        self.ec2client1 = self.spssession1.client('ec2')
        self.ec2client2 = self.spssession2.client('ec2')
        self.ec2clients = [self.ec2client1, self.ec2client2]

        feature_dir = os.path.dirname(sys.modules[self.__class__.__module__].__file__)
        self.sqa3_ecva_key = feature_dir + "/" + self.tb_params[self.drive_data["appliance_key_name"][0]]
        self.sqa3_ecvb_key = feature_dir + "/" + self.tb_params[self.drive_data["appliance_key_name"][1]]
        self.tga = createSpecificTgInfos(["sqa3-aws-tga1"], ssh_private_key=self.sqa3_ecva_key)
        self.tgb = createSpecificTgInfos(["sqa3-aws-tgb1"], ssh_private_key=self.sqa3_ecvb_key)
        self.tgs = [self.tga[0], self.tgb[0]]
        self.tg1_eth1_ip = self.tb_params['TG1_DPIP']
        self.tg2_eth1_ip = self.tb_params['TG2_DPIP']
        self.gmsrest = GmsRest()
        #self.sp_rest = RestURL()

        self.sqa3_ecva_wan0 = self.drive_data['sqa3_ecva_wan_address'][0]
        self.sqa3_ecva_wan3 = self.drive_data['sqa3_ecva_wan_address'][1]
        self.sqa3_ecva_wan15 = self.drive_data['sqa3_ecva_wan_address'][2]

        self.sqa3_ecvb_wan0 = self.drive_data['sqa3_ecvb_wan_address'][0]
        self.sqa3_ecvb_wan3 = self.drive_data['sqa3_ecvb_wan_address'][1]
        self.sqa3_ecvb_wan15 = self.drive_data['sqa3_ecvb_wan_address'][2]

        self.sqa3_wan0 = self.drive_data['sqa3_wan_interfaces'][0]
        self.sqa3_wan3 = self.drive_data['sqa3_wan_interfaces'][1]
        self.sqa3_wan15 = self.drive_data['sqa3_wan_interfaces'][2]

        self.sqa3_ecva_wan0_ip = self.drive_data["ecva-wan-ip"][0]
        self.sqa3_ecva_wan3_ip = self.drive_data["ecva-wan-ip"][1]
        self.sqa3_ecva_wan15_ip = self.drive_data["ecva-wan-ip"][2]
        self.sqa3_ecvb_wan0_ip = self.drive_data["ecvb-wan-ip"][0]
        self.sqa3_ecvb_wan3_ip = self.drive_data["ecvb-wan-ip"][1]
        self.sqa3_ecvb_wan15_ip = self.drive_data["ecvb-wan-ip"][2]

        self.wan_interfaces = [i.split('-')[-1] for i in self.drive_data['sqa3_wan_interfaces']]

        self.wan_labels = self.gmsrest.getWANLabels()
        self.mode = "ipsec_udp"
        self.port = 12000
        self.cross = False
        self.firewall_mode = False

        self.BIO_name = self.drive_data['bio_name'][0]
        self.auto_nat = self.drive_data['nat-flag'][0]

        self.label1 = self.drive_data['labels'][0]
        self.label2 = self.drive_data['labels'][1]
        self.label3 = self.drive_data['labels'][2]
        self.label4 = self.drive_data['labels'][3]
        self.label5 = self.drive_data['labels'][4]
        self.label6 = self.drive_data['labels'][5]

        self.ports = None  # verifyFlowsCount method need self.port to be set in system_vxoa_temp.py

        self.init()

    def startOverlayManager(self):
        self.step.genStep("Config Overlay Manager Settings  tunnel to %s" % self.mode)
        manager_data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        if manager_data['settings'] == None:
            manager_data['enable'] = False
            manager_data['overwriteExistingTunnels'] = True
            manager_data['tunnelMode'] = None
            manager_data['settings'] = {}
            setting = {
                "jitter": 0,
                "autoMtu": True,
                "dpdDelay": 10,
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
                "mtu": 900,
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
        manager_data['enable'] = True
        manager_data["ipsecUdpGlobalPort"] = 12000
        manager_data["overwriteExistingTunnels"] = True
        for i in manager_data['settings']:
            manager_data['settings'][i]['mode'] = "ipsec_udp"
        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, manager_data)

    def createBIO(self, BIOdetail=None):
        self.step.genStep("Creating overlays")
        if BIOdetail is None:
            BIOdetail = {'name': "ipsec_udp_test",
                       'wanPorts': {"primary": ['1', '2'], "backup": []},
                       'boostTraffic': True,
                       'zoneId': 0,
                       'overlayFallbackOption': '3',
                       'internetPolicy': {"policyList": ["backhaul_via_overlay"], "localBreakout": {"primary": [], "backup": []}},
                       'match': {"overlayAcl": "{\"data\":{\"Overlay_ipsec_udp_test\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        if self.cross:
            BIOdetail['wanPorts']['multiCrossConnect'] = {'Group1': ['1', '2']}
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.ol_id = self.gmsrest.addOverlay(BIOdetail)
        self.step.genInfo("Overlays created")

    def verifyTunnelsUpCount(self, sp, expected_tunnels, mode='ipsec_udp', port=None):
        self.step.genStep("Verify expected tunnels up count: {}".format(expected_tunnels))
        for index in range(300):
            self.step.genInfo("Loop [{}]".format(index))
            tunnel_ids = applianceGetBySp(RestURL.TUNNELALLIDS, sp)
            tunnels = list(filter(lambda x: x.startswith("tunnel_"), tunnel_ids))
            if len(tunnels) == expected_tunnels:
                tun_up = appliancePostBySp(RestURL.GETSTATEMULTIPLETUNNELS, tunnels, sp)
                count1 = 0
                for i in tun_up.values():
                    if 'Up' in i['oper']:
                        count1 += 1
                if count1 == expected_tunnels:
                    tun_ipsec = appliancePostBySp(RestURL.GETMULTIPLETUNNELS, tunnels, sp)
                    count2 = 0
                    count3 = 0
                    for i in tun_ipsec.values():
                        if mode == i['mode']:
                            if port:
                                if str(port) == i['ipsec_udp_dport'] == i['ipsec_udp_sport']:
                                    count2 += 1
                            else:
                                count2 += 1
                        elif 'ipsec' == i['mode']:
                            count3 += 1
                    if count2 == expected_tunnels:
                        self.step.genInfo(tun_up)
                        break
                    if count3 > 0:
                        assert_equal(count3, 0, "IPsec tunnels create, change tunnel setting to create ipsec udp tunnels")
            time.sleep(10)
        if count2 == expected_tunnels:
            self.step.genInfo("Tunnels expected: %s, actual: %s" % (expected_tunnels, len(tun_ipsec)))
            return tunnels
        else:
            self.step.genInfo("Tunnels expected: %s, actual: %s" % (expected_tunnels, len(tun_ipsec)))

    def enableNATFlagUnderDeployment(self, sp, nat1='', nat2='', nat3=''):
        self.step.genStep("Under deployment page change NAT setting for wan interfaces on appliance")
        old_rest1 = applianceGetBySp(RestURL.DEPLOYMENT, sp)
        self.old_rest1= copy.deepcopy(old_rest1)
        for intf in old_rest1['modeIfs']:
            if intf['ifName'] == self.wan_interfaces[0]:
                intf['applianceIPs'][0]['behindNAT'] = nat1
            if intf['ifName'] == self.wan_interfaces[1]:
                intf['applianceIPs'][0]['behindNAT'] = nat2
            if intf['ifName'] == self.wan_interfaces[2]:
                intf['applianceIPs'][0]['behindNAT'] = nat3
        appliancePostBySp(RestURL.DEPLOYMENT, old_rest1, sp)

    def configureLabelUnderDeployment(self, sp, label1, label2, label3):
        self.step.genStep("Under deployment page change labels for wan interfaces on appliance")
        old_rest1 = applianceGetBySp(RestURL.DEPLOYMENT, sp)
        self.old_rest1 = copy.deepcopy(old_rest1)
        for intf in old_rest1['modeIfs']:
            if intf['ifName'] == self.wan_interfaces[0]:
                intf['applianceIPs'][0]['label'] = label1
            if intf['ifName'] == self.wan_interfaces[1]:
                intf['applianceIPs'][0]['label'] = label2
            if intf['ifName'] == self.wan_interfaces[2]:
                intf['applianceIPs'][0]['label'] = label3
        appliancePostBySp(RestURL.DEPLOYMENT, old_rest1, sp)

    def restoreDeployment(self):
        self.step.genStep("Restore Deployment")
        for sp in self.sps:
            self.enableNATFlagUnderDeployment(sp, nat1=self.auto_nat, nat2=self.auto_nat, nat3=self.auto_nat)
            self.configureLabelUnderDeployment(sp, label1=self.label1, label2=self.label2, label3=self.label3)
            self.configureFirewallModeUnderDeployment(sp)

    def configureFirewallModeUnderDeployment(self, sp, f_mode1=0, f_mode2=0, f_mode3=0):
        self.step.genStep("Under deployment page change firewall mode for wan interfaces on appliance")
        old_rest1 = applianceGetBySp(RestURL.DEPLOYMENT, sp)
        for intf in old_rest1['modeIfs']:
            if intf['ifName'] == self.wan_interfaces[0]:
                intf['applianceIPs'][0]['harden'] = f_mode1
            if intf['ifName'] == self.wan_interfaces[1]:
                intf['applianceIPs'][0]['harden'] = f_mode2
            if intf['ifName'] == self.wan_interfaces[2]:
                intf['applianceIPs'][0]['harden'] = f_mode3
        appliancePostBySp(RestURL.DEPLOYMENT, old_rest1, sp)

    def getSpWanPublicIp(self, sp):
        self.step.genStep("verify the public ips for wan interfaces on appliance")
        sp1_wan_public_ip = {}
        if_info = applianceGetBySp(RestURL.NETWORK_INTERFACES, sp)['ifInfo']
        for ifc in if_info:
            sp1_wan_public_ip[ifc['ifname']] = ifc['publicIp']
        return sp1_wan_public_ip

    def waitForPublicIpDiscovery(self, sp, interface, public_ip):
        for i in range(40):
            public_ips = self.getSpWanPublicIp(sp)
            if public_ips[interface] == public_ip:
                wan0_public_ip = public_ips[interface]
                break
            else:
                time.sleep(10)
        return wan0_public_ip

    def sendTraffic(self):
        self.step.genStep("Send ping traffic from tga to tgb.")
        self.tgs[0]['tgsess'].execute('nohup ping %s &' % self.tg2_eth1_ip)
        time.sleep(3)

    def abortTraffic(self):
        self.step.genStep("Abort traffic.")
        self.tgs[0]['tgsess'].execute('pkill ping')

    def restoreIPSecUdpPortOnGMS(self):
        self.step.genStep("Restore default IPSec Udp Port to %s on GMS" % self.port)
        manager_data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        manager_data["ipsecUdpGlobalPort"] = self.port
        manager_data["enable"] = True
        manager_data["overwriteExistingTunnels"] = True
        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, manager_data)
        time.sleep(10)

    def changeIPSecUdpPortOnGMS(self):
        self.step.genStep("Change default IPSec Udp Port to %s on GMS" % self.udp_port)
        manager_data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        manager_data["ipsecUdpGlobalPort"] = 13000
        manager_data["enable"] = True
        manager_data["overwriteExistingTunnels"] = True
        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, manager_data)
        time.sleep(40)

    def tearDown(self):
        try:
            self.step.genStep("Restore settings as part of Tear down process.")
            self.abortTraffic()
            self.restoreDeployment()
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            # if self.ol_id:
            #     # delete overlay
            #     self.gmsrest.delOverlays(self.ol_id)
            if self.firewall_mode:
                self.configureFirewallModeUnderDeployment(self.sps[0])
                self.configureFirewallModeUnderDeployment(self.sps[1])
            self.restoreIPSecUdpPortOnGMS()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)