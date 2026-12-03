import pytest
import copy

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.Automated,
    pytest.mark.vxoa_ddos_icsa,
    pytest.mark.test_50_verify_firewall_protection_with_subinterface_underlay,
    pytest.mark.subinterface
]
class Test_50_Verify_Firewall_Protection_With_Subinterface_Underlay(Systemvxoaicsaddos,TestCase):
    """
    VXOA-00XX: Test_50_Verify_Firewall_Protection_With_Subinterface_Underlay
    author: <redacted>
    Categiry/Group: vxoa_ddos_icsa
    Feature: Firewall Protection Profile
    Supported version: <redacted-ip>
    Description: Verify FPP funtionality with subinterface.
    Steps:
    1. Configure FPP
    2. Configure Subinterface underlay tunnel
    3. Send traffic via the tunnel and verify that the traffic is monitored by DDOS
    Testcase Covered:
    1. Verify firewall protection profile with for sub interface underlay tunnels.
    """
    def init(self):
        self.sps = ApMgmGlobals.getallAppliance()
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.zone_name = "Default"
        self.seg_name = "Default"
        self.profile_name = "custom_threshold"
        self.security_settings="3_way"
        self.preset_threshold_type = "custom"
        self.testbed_params = unittest_globals.UnitTestGlobals.getTestbed().testbed['parameters']
        self.tga_eth1_ip = self.getIntfIP(sess= self.tg_ses[0],intf="eth1",cli_type='tgcli')
        self.ol_name = "custom_threshold"
        self.min_max_action = copy.deepcopy(self.drive_data['min_max_action'])
        self.classification = copy.deepcopy(self.drive_data['classification'])
        self.metric = copy.deepcopy(self.drive_data['metric'])
        self.protocol = copy.deepcopy(self.drive_data['protocol'])
        self.src_ip = self.testbed_params["TG2_DPIP"]
        self.dst_ip = self.testbed_params["TG1_DPIP"]
        self.tid = {
                "0": {
                    "self": 0,
                    "classification": "aggregate",
                    "enable": True,
                    "is_custom_type": True,
                    "max_action": "log",
                    "max_value": 0,
                    "max_value_percent": 2,
                    "metric": "new-flows",
                    "min_action": "log",
                    "min_value": 0,
                    "min_value_percent": 1,
                    "protocol": "tcp"
                },
                "1": {
                    "self": 1,
                    "classification": "aggregate",
                    "enable": True,
                    "is_custom_type": True,
                    "max_action": "drop-excess",
                    "max_value": 0,
                    "max_value_percent": 0.1,
                    "metric": "new-flows",
                    "min_action": "aggressive-ageing",
                    "min_value": 0,
                    "min_value_percent": 0.05,
                    "protocol": "udp"
                },
                "2": {
                    "self": 2,
                    "classification": "aggregate",
                    "enable": True,
                    "is_custom_type": True,
                    "max_action": "log",
                    "max_value": 0,
                    "max_value_percent": 0.1399999976158142,
                    "metric": "embryonic-flows",
                    "min_action": "log",
                    "min_value": 0,
                    "min_value_percent": 0.05999999761581421,
                    "protocol": "icmp"
                },
                "3": {
                    "self": 3,
                    "classification": "aggregate",
                    "enable": True,
                    "is_custom_type": True,
                    "max_action": "drop-excess",
                    "max_value": 0,
                    "max_value_percent": 50,
                    "metric": "concurrent-flows",
                    "min_action": "aggressive-ageing",
                    "min_value": 0,
                    "min_value_percent": 25,
                    "protocol": "ip"
                },
                "4": {
                    "self": 4,
                    "classification": "aggregate",
                    "enable": True,
                    "is_custom_type": True,
                    "max_action": "log",
                    "max_value": 0,
                    "max_value_percent": 1.109976158142,
                    "metric": "embryonic-flows",
                    "min_action": "log",
                    "min_value": 0,
                    "min_value_percent": 0.599999761581421,
                    "protocol": "all"
                }
            }
        self.proto = 'udp'
        #self.tgaeth1 = self.tb_para["tga-eth1"]
        self.vlan_id = 10
        self.lanInterfaceName = "lan0"
        self.wanInterfaceName = "wan0"
        self.tg_ip_subnet = '.'.join(re.split(r'\.', self.dst_ip)[0:2])
        self.tg_vlan_ip = str(self.tg_ip_subnet) + '.' + str(self.vlan_id) + '.20'
        self.broadcast_ip = '.'.join(re.split(r'\.', self.tg_vlan_ip)[0:3]) + '.255'
        self.lan_vlan_ip = '.'.join(re.split(r'\.', self.tg_vlan_ip)[0:3]) + '.10'
        self.tgb_vlan_id = 20
        self.tgb_ip_subnet = '.'.join(re.split(r'\.', self.src_ip)[0:2])
        self.tgb_vlan_ip = str(self.tgb_ip_subnet) + '.' + str(self.tgb_vlan_id) + '.20'
        self.tgb_broadcast_ip = '.'.join(re.split(r'\.', self.tgb_vlan_ip)[0:3]) + '.255'
        self.lanb_vlan_ip =  '.'.join(re.split(r'\.', self.tgb_vlan_ip)[0:3]) + '.10'
        self.tga_vlan_subnet = '.'.join(re.split(r'\.', self.tg_vlan_ip)[0:3]) + '.0'
        self.tgb_vlan_subnet = '.'.join(re.split(r'\.', self.tgb_vlan_ip)[0:3]) + '.0'
        self.wanem_vlan_subnet = '.'.join(re.split(r'\.', self.sp0_wan0_ip)[0:2])
        self.wanem_eth1_vlan_ip = str(self.wanem_vlan_subnet) +'.' + str(self.vlan_id) + '0.1'
        self.wanem_eth2_vlan_ip = str(self.wanem_vlan_subnet) +'.' + str(self.tgb_vlan_id) + '0.1'
        self.wana_vlan_ip = '.'.join(re.split(r'\.', self.wanem_eth1_vlan_ip)[0:3]) + '.10'
        self.wanb_vlan_ip = '.'.join(re.split(r'\.', self.wanem_eth2_vlan_ip)[0:3]) + '.10'
        self.wanem_eth1_broadcast_ip = '.'.join(re.split(r'\.', self.wanem_eth1_vlan_ip)[0:3]) + '.255'
        self.wanem_eth2_broadcast_ip = '.'.join(re.split(r'\.', self.wanem_eth2_vlan_ip)[0:3]) + '.255'
        self.wanem_eth1_vlan_subnet = '.'.join(re.split(r'\.', self.wanem_eth1_vlan_ip)[0:3]) + '.0'
        self.wanem_eth2_vlan_subnet = '.'.join(re.split(r'\.', self.wanem_eth2_vlan_ip)[0:3]) + '.0'
        
        pass

    def before(self):
        self.ecva_json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])

        self.ecvb_json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])

        self.removeSubInterfaces(self.sps[0], self.ecva_json_data, self.lanInterfaceName, self.vlan_id,
                                 self.lan_vlan_ip)
        self.removeSubInterfaces(self.sps[1], self.ecvb_json_data, self.lanInterfaceName, self.tgb_vlan_id,
                                 self.lanb_vlan_ip)
        self.removeSubInterfaces(self.sps[0], self.ecva_json_data, self.wanInterfaceName, self.vlan_id,
                                 self.wana_vlan_ip)
        self.removeSubInterfaces(self.sps[1], self.ecvb_json_data, self.wanInterfaceName, self.tgb_vlan_id,
                                 self.wanb_vlan_ip)
        self.ecva_json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.ecva_orig_deploymentjson = copy.deepcopy(self.ecva_json_data)
        self.step.genInfo(str(self.ecva_json_data))
        self.ecvb_json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.ecvb_orig_deploymentjson = copy.deepcopy(self.ecvb_json_data)
        self.step.genInfo(str(self.ecvb_json_data))
        self.step.genStep("Remove all the sub interface in tg and wanem")
        self.tg_ses[0].execute('ip link delete eth1.%s' % self.vlan_id)
        self.tg_ses[0].execute('ip route delete %s/24' % self.tgb_vlan_subnet)
        self.tg_ses[1].execute('ip link delete eth1.%s' % self.vlan_id)
        self.tg_ses[1].execute('ip route delete %s/24' % self.tga_vlan_subnet)
        self.wanem1_sess.execute('ip link delete eth1.%s' % self.vlan_id)
        self.wanem1_sess.execute('ip link delete eth2.%s' % self.tgb_vlan_id)
        self.wanem1_sess.execute('ip route del %s/24' % self.wanem_eth1_vlan_subnet)
        self.wanem1_sess.execute('ip route del %s/24' % self.wanem_eth2_vlan_subnet)
        self.wanem1_sess.execute("ip route del %s/24" % self.tga_vlan_subnet)
        self.wanem1_sess.execute("ip route del %s/24" % self.tgb_vlan_subnet)

    def after(self):
        tunnel_sps = [self.spsessions[0], self.spsessions[1]]
        self.tunnels = [
            # [Tunnel Alias, Local IP, Remote IP, Appliance]
            ['sp0_sp1', self.wana_vlan_ip, self.wanb_vlan_ip, 0],
            ['sp1_sp0', self.wanb_vlan_ip, self.wana_vlan_ip, 1]
        ]
        self.configTunnels(tunnel_sps, 'udp')
        pass

    def test_50_verify_firewall_protection_with_subinterface_passthrough(self):
        self.init()
        self.before()
        self.nepk_list = self.getAllApplianceID()
        self.step.genInfo("Get Zone Id's for ")
        zone_id = self.get_seg_zone_id(zone_name=self.zone_name, seg_name=self.seg_name)
        self.step.genInfo("Remove all existing profiles on ECVA i.e %s" % self.sps[0]['name'])
        protection_profile = {
            "profileMaps": [],
            "profiles": []
        }
        postGmsRestSession(GmsRestURL.PROTECTION_PROFILE % self.nepk_list[0], protection_profile)
        self.step.genInfo("Configure a protection profile with custom threshold enabled")
        profile_maps = [[zone_id, self.profile_name]]


        self.add_firewall_protection_profile(security_settings=self.security_settings, sp_nepk=self.nepk_list[0],
                                             profile_name=self.profile_name, profile_maps=profile_maps, ZoneId=zone_id,
                                             preset_threshold_type=self.preset_threshold_type, tid = self.tid)
        self.spsessions[0].execute("clear ddos stats")
        self.spsessions[0].execute("config terminal")
        self.spsessions[0].execute("ddos enable")
        self.step.genStep("Reset flows in appliances")
        all_th_action = self.get_min_max_action_list(proto=self.proto, tid=self.tid)


        self.step.genInfo("=====================================================")
        self.step.genInfo("Verify Firewall Protection Profile with subinterface.")
        self.step.genInfo("=====================================================")

        self.configureSubInterfaceFromAppliance(json_data=self.ecva_json_data, sp= self.sps[0],interface_name=self.lanInterfaceName,
                                                vlan_id=self.vlan_id, vlan_int_ip=self.lan_vlan_ip)
        self.ecva_json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.configureSubInterfaceFromAppliance(json_data=self.ecva_json_data, sp=self.sps[0],
                                                interface_name=self.wanInterfaceName,
                                                vlan_id=self.vlan_id, vlan_int_ip=self.wana_vlan_ip,wan_next_hop=self.wanem_eth1_vlan_ip)
        self.step.genStep("Configure subinterface on tga")
        self.tg_ses[0].execute("vconfig add eth1 %s" % self.vlan_id)
        self.tg_ses[0].execute(("ifconfig eth1.%s %s netmask 255.255.255.0 broadcast %s up") % (
            self.vlan_id, self.tg_vlan_ip, self.broadcast_ip))

        self.tg_ses[0].execute("ip route add %s/24 via %s dev eth1.%s"%(self.tgb_vlan_subnet,self.lan_vlan_ip,self.vlan_id))
        #self.clearLogs()

        self.configureSubInterfaceFromAppliance(json_data=self.ecvb_json_data,sp= self.sps[1], interface_name=self.lanInterfaceName,
                                                vlan_id=self.vlan_id, vlan_int_ip=self.lanb_vlan_ip)
        self.ecvb_json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.configureSubInterfaceFromAppliance(json_data=self.ecvb_json_data, sp=self.sps[1],
                                                interface_name=self.wanInterfaceName,
                                                vlan_id=self.tgb_vlan_id, vlan_int_ip=self.wanb_vlan_ip,wan_next_hop=self.wanem_eth2_vlan_ip)
        # self.clearLogs()
        self.step.genStep("Configure subinterface on tgb")
        self.tg_ses[1].execute("vconfig add eth1 %s" % self.vlan_id)
        self.tg_ses[1].execute(("ifconfig eth1.%s %s netmask 255.255.255.0 broadcast %s up") % (
        self.vlan_id, self.tgb_vlan_ip, self.tgb_broadcast_ip))

        self.tg_ses[1].execute("ip route add %s/24 via %s dev eth1.%s" % (self.tga_vlan_subnet, self.lanb_vlan_ip,self.vlan_id))
        time.sleep(20)

        self.step.genStep("Configure subinterface on wanem eth1")
        self.wanem1_sess.execute("vconfig add eth1 %s" % self.vlan_id)
        self.wanem1_sess.execute(("ifconfig eth1.%s %s netmask 255.255.255.0 broadcast %s up") % (
            self.vlan_id, self.wanem_eth1_vlan_ip, self.wanem_eth1_broadcast_ip))

        self.step.genStep("Configure subinterface on wanem eth2")
        self.wanem1_sess.execute("vconfig add eth2 %s" % self.tgb_vlan_id)
        self.wanem1_sess.execute(("ifconfig eth2.%s %s netmask 255.255.255.0 broadcast %s up") % (
            self.tgb_vlan_id, self.wanem_eth2_vlan_ip, self.wanem_eth2_broadcast_ip))

        self.wanem1_sess.execute("ip route add %s/24 via %s dev eth1.%s" % (self.tga_vlan_subnet, self.wanem_eth1_vlan_ip,self.vlan_id))
        self.wanem1_sess.execute("ip route add %s/24 via %s dev eth2.%s" % (self.tgb_vlan_subnet, self.wanem_eth2_vlan_ip,self.tgb_vlan_id))

        self.after()

        self.send_ping_or_tcp_or_udp(src_ip=self.tgb_vlan_ip, tg=self.tg_ses[1],
                                     dst_ip=self.tg_vlan_ip,
                                     t_type="flood", proto=self.proto, dst_port="554")
        self.verify_threshold_stats(sess=self.spsessions[0], zone_name=self.zone_name, seg_name=self.seg_name,
                                    all_th_action=all_th_action, verify_all=False,skip_wait=False)

        self.verify_firewall_log(sess=self.spsessions[0], src_ip="")

        self.clear_config(tg=self.tg_ses[1], sess=self.spsessions[0])

        self.flowdetails = self.getFlowDetailRest(self.tgb_vlan_ip,self.tg_vlan_ip , '554', self.sps[0])
        assert_equal(self.flowdetails['General']['Firewall Protection']['DoS Monitored'], 'Yes')
        assert_equal(self.flowdetails['General']['Route']['Rx Action'], 'sp0_sp1')
        self.tg_ses[1].execute('pkill hping3')
        self.spsessions[0].execute("clear ddos stats")


    def tearDown(self):
        deleteTunnel(self.spsessions)
        self.step.genStep('Restore settings.')
        self.step.genInfo("Restore deployment for appliance.")
        self.step.genInfo(self.ecva_orig_deploymentjson)
        ret = appliancePostBySp(RestURL.DEPLOYMENT, self.ecva_orig_deploymentjson,self.sps[0])
        ret = appliancePostBySp(RestURL.DEPLOYMENT, self.ecvb_orig_deploymentjson, self.sps[1])
        self.step.genInfo("Remove all existing profiles on ECVA i.e %s" % self.sps[0]['name'])
        pp_json = getGmsRestSession(GmsRestURL.PROTECTION_PROFILE % self.nepk_list[0])
        pp_json['profiles'] = []
        pp_json['profileMaps'] = []
        postGmsRestSession(GmsRestURL.PROTECTION_PROFILE % self.nepk_list[0], pp_json)
        self.before()












