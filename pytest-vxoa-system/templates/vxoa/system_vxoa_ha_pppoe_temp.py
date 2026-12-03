# coding=utf-8
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
from testsuites.system.common.TelnetTools import *
from testsuites.system.common.OSPF_SP_lib import *
from testsuites.system.common.OSPF_VR_lib import *
from testsuites.system.common.system_mega_tun_helpers import *
from testsuites.system.common.system_helpers import *
from testsuites.system.common.Flowlib import *
from conftest import assert_equal
import time
import pdb
import re

class SystemVxoaHaPppoeTemp(unittest.TestCase):
    """
    Library for Edge-HA with PPPoE

    """

    def init(self):
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.sp1_ne = [x for x in appliances if x['hostName'].endswith('a1')][0]['id']
        self.sp2_ne = [x for x in appliances if x['hostName'].endswith('a2')][0]['id']
        self.nepks = [self.sp1_ne, self.sp2_ne]
        self.sp_name = ['ecva', 'ecva2']
        self.vrs_name = self.drive_data['vrs_name']
        self.vrs = createSpecificVRInfo(self.vrs_name)
        self.sps = []
        for name in self.sp_name:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.sp1 = self.spsessions[0]
        self.sp2 = self.spsessions[1]

        self.gmsrest = GmsRest()

        self.flowHelp = FlowsHelpers()

        self.flowthings = Flowlib()
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.step.genInfo('Testbed Params: %s' % self.tb_params)
        self.sp2_lan0 = self.tb_params['ecva2-lan0-ip']
        self.sp2_lan1 = self.tb_params['ecva2-lan0-ip']  # Unnecessary
        self.sp2_wan0 = self.tb_params['ecva2-wan0-ip']  # U
        self.sp2_wan1 = self.tb_params['ecva2-wan1-ip']  # U
        self.sp2_wan2 = self.tb_params['ecva2-wan1-ip']  # ***
        self.step.genInfo("self.sp2_lan0 = %s" % self.sp2_lan0)
        self.sp1_lan0 = self.tb_params['ecva1-lan0-ip']
        self.sp1_wan0 = self.tb_params['ecva1-wan0-ip']
        self.sp1_wan1 = self.tb_params['ecva1-wan1-ip']  # U
        self.sp1_wan2 = self.tb_params['ecva1-wan1-ip']  # ***
        self.step.genInfo("self.sp1_lan0 = %s" % self.sp1_lan0)
        self.step.genInfo("self.sp1_wan0 = %s " % self.sp1_wan0)
        self.step.genInfo("self.sp1_wan1 = %s " % self.sp1_wan1)
        self.step.genInfo("self.sp1_wan2 = %s " % self.sp1_wan2)
        self.vra1_g1 = self.tb_params['VR1-g1']
        self.vra1_g2 = self.tb_params['VR1-g2']
        self.vra2_g1 = self.tb_params['VR5-g1']
        self.vra2_g2 = self.tb_params['VR5-g2']
        self.vra3_g1 = self.tb_params['VR6-g1']
        self.vra3_g2 = self.tb_params['VR6-g2']
        self.tga1_eth1 = self.tb_params['tga1-eth1']
        self.tgb1_eth1 = self.tb_params['tgb1-eth1']
        self.tgb2_eth1 = self.tb_params['tgb2-eth1']
        self.vrrpip = (lab_credentials.get('ip_1655'))
        self.vrrpip_32 = (lab_credentials.get('ip_1655') + "/32")
        self.vrrpip_24 = (lab_credentials.get('ip_1654') + "/24")
        self.appName = "fwsgen-ecva2"
        self.spip1 = self.sps[0]["mgmt_addr"]
        self.spip2 = self.sps[1]["mgmt_addr"]
        # PPPoE settings
        self.pppoe_id = 0
        self.pppoe_name = 'ppp0'
        self.pppoe_if = 'wan1'
        self.pppoe_rtr = 'rtr3'
        self.pppoe_user = 'admin'
        self.pppoe_pwd = lab_credentials.get('lab_password')
        self.pppoe_auth = 'pap'
        self.pppoe_config = [
            # [user, pwd, 'bba-group', 'virtual-template', 'GigabitEthernet', 'address pool', 'ip']
            [self.pppoe_user, self.pppoe_pwd, 'bba1', 1, 1, 'pool1', self.sp1_wan1]
        ]
        self.pppoe_config_2 = [[self.pppoe_user, self.pppoe_pwd, 'bba1', 1, 1, 'pool1', self.sp2_wan1]]
        self.wan_labels = self.drive_data['wan_labels']
        self.vrrp_priority = [140, 130]
        self.vrrp_rest_type = 'gms'
        self.init()
        self.beyond821 = compareApplianceVersion(self.spsessions[0], "8.2.1")

    def deleteVRRP(self, sp_session):
        self.step.genStep('Delete all existing VRRP configurations')
        sp_session.execute('no cli session paging enable')
        output = sp_session.execute('show vrrp brief')
        lines = output.split("\r\n")
        lines_count = len(lines)
        for j in range(lines_count):
            row = lines[j].strip().split()
            if row[0] != "show" and row[0] != "Intf" and row[0] != "%":
                sp_session.execute('no interface %s vrrp %s' % (row[0], row[1]))
        sp_session.execute('wr m')

    def _add_Lan_WAN_label(self, interface=None, sp=None, lable=None, type=None):
        label_id = self.get_label_id(label_names=[lable], int_type=type)
        self.output = applianceGetBySp(RestURL.DEPLOYMENT, sp)
        status = False
        for j,i in enumerate(self.output["modeIfs"]):
            if i["ifName"] == interface:
                self.output["modeIfs"][j]["applianceIPs"][0]["label"]=label_id[0]
                status=True
            else:
                continue
        appliancePostBySp(tail_url=RestURL.DEPLOYMENT, data=self.output, sp=sp)
        return status

    def create_label(self, type="wan", name=None, active=True):
        self.step.genStep("Creating label %s." % name)
        labels = getGmsRestSession(GmsRestURL.GMS_INTERFACELABELS)
        label_ids =[]
        for label_type, label_details in list(labels.items()):
            if label_type == type:
                for label_id, detail in list(label_details.items()):
                    label_ids.append(label_id)
                    if detail['name'] == name:
                        self.step.genInfo("Label already exist. will not create any label")
                        return True
        label_ids.sort()
        curr_max_label_id = label_ids[-1]
        next_label_id = int(curr_max_label_id) + 1
        labels[type][next_label_id] = {"name": name, "topology": 0, "active": active}
        postGmsRestSession(GmsRestURL.GMS_INTERFACELABELS, labels)
        time.sleep(60) # waiting for labels to get pushed to appliances
        self.step.genInfo("Label %s created." % name)

    def get_label_id(self, label_names=[], int_type="wan"):
        self.step.genInfo("Getting Interface label ids from orchestrator")
        if int_type == "wan":
            labels = getGmsRestSession(GmsRestURL.GMS_INTERFACELABELS_WAN)
        if int_type == "lan":
            labels = getGmsRestSession(GmsRestURL.GMS_INTERFACELABELS_LAN)
        label_name_id={}
        label_ids = []
        if not label_names:
            for l_id, val in list(labels.items()):
                label_name_id[val['name']] = l_id
            return label_name_id
        elif label_names != ['']:
            for label in label_names:
                for l_id, val in list(labels.items()):
                    if val['name'] == label:
                        label_ids.append(l_id)
                        break
            self.step.genInfo(str(label_names))
            assert len(label_ids) == len(label_names), "Some labels are not present in orchestrator"
            return label_ids

    def configVRRP(self, restore=False):
        if restore:
            self.step.genStep('Restore VRRP')
            spa_commands = ['no interface lan0 vrrp 50']
            list(map(lambda x: self.spsessions[0].execute(x), spa_commands))

            spc_commands = ['no interface lan0 vrrp 50']
            list(map(lambda x: self.spsessions[1].execute(x), spc_commands))
        else:
            self.step.genStep('Config VRRP')
            spa_commands = [('interface lan0 vrrp 50 ip ' + lab_credentials.get('ip_1655')),
                            'interface lan0 vrrp 50 admin up',
                            'no interface lan0 vrrp 50 debug packet-trace',
                            'interface lan0 vrrp 50 description ""',
                            'interface lan0 vrrp 50 preempt',
                            'interface lan0 vrrp 50 priority 130',
                            'interface lan0 vrrp 50 timers advertise 1',
                            'interface lan0 vrrp 50 timers holddown 10']
            list(map(lambda x: self.spsessions[0].execute(x), spa_commands))

            spc_commands = [('interface lan0 vrrp 50 ip ' + lab_credentials.get('ip_1655')),
                            'interface lan0 vrrp 50 admin up',
                            'no interface lan0 vrrp 50 debug packet-trace',
                            'interface lan0 vrrp 50 description ""',
                            'interface lan0 vrrp 50 preempt',
                            'interface lan0 vrrp 50 priority 120',
                            'interface lan0 vrrp 50 timers advertise 1',
                            'interface lan0 vrrp 50 timers holddown 10']
            list(map(lambda x: self.spsessions[1].execute(x), spc_commands))

    def configureHA(self):
        ha_data = getGmsRestSession(GmsRestURL.HAGROUPS)
        # self.startOverlayManager()
        if len(ha_data) == 0:
            self.step.genStep('Configure HA')
            appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
            a_ne = [x for x in appliances if x['hostName'].endswith('a1')][0]['id']
            c_ne = [x for x in appliances if x['hostName'].endswith('a2')][0]['id']
            a_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % a_ne)
            c_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % c_ne)
            a_deployment['sysConfig']['haIf'] = 'lan1'
            c_deployment['sysConfig']['haIf'] = 'lan1'
            a_deployment['modeIfs'].append({"devNum": "rtr4", "ifName": "lan1","applianceIPs": [{
                    "ip": (lab_credentials.get('ip_2854')), "mask": 30, "wanNexthop": (lab_credentials.get('ip_2855')), "dhcp": False, "lanSide": False,
                    "wanSide": True, "label": self.wan_label_ids[3], "harden": 0, "behindNAT": "none", "maxBW": {"outbound": "4000"},
                    "haif": True, "zone": 0, "vrf": 0, "vlan": 100}, {"ip": (lab_credentials.get('ip_2857')), "mask": 30, "wanNexthop": (lab_credentials.get('ip_2858')),
                    "dhcp": False, "lanSide": False, "wanSide": True, "label": self.wan_label_ids[1], "harden": 0, "behindNAT": "none",
                    "maxBW": {"outbound": "4000"}, "haif": True, "zone": 0, "vrf": 0, "vlan": 101}], "side": "wan"
                })
            a_deployment['modeIfs'].append({"devNum": "rtr5","ifName": "lan1", "applianceIPs": [{
                    "ip": (lab_credentials.get('ip_2861')), "mask": 30, "wanNexthop": "", "dhcp": False, "lanSide": True,"wanSide": False,
                    "label": "", "harden": 0, "behindNAT": "none", "maxBW": {}, "haif": True, "zone": 0, "vrf": 0,
                    "vlan": 102}, { "ip": (lab_credentials.get('ip_2863')), "mask": 30, "wanNexthop": "", "dhcp": False, "lanSide": True,
                    "wanSide": False, "label": "", "harden": 0, "behindNAT": "none", "maxBW": {}, "haif": True,
                    "zone": 0, "vrf": 0, "vlan": 103}], "side": "lan"})
            a_deployment["sysConfig"]['haSyncInfo'] = {"haSyncInterface": "lan1.164", "localIP": (lab_credentials.get('ip_2866')),
                                                       "peerIP": (lab_credentials.get('ip_2867')), "vlanMask": 30}
            c_deployment['modeIfs'].append({"devNum": "rtr4", "ifName": "lan1", "applianceIPs": [{"ip": (lab_credentials.get('ip_2855')),
                    "mask": 30, "wanNexthop": "", "dhcp": False, "lanSide": True, "wanSide": False, "label": "",
                    "harden": 0, "behindNAT": "none", "maxBW": {}, "haif": True, "zone": 0, "vrf": 0, "vlan": 100}, {"ip": (lab_credentials.get('ip_2858')),
                    "mask": 30, "wanNexthop": "", "dhcp": False, "lanSide": True, "wanSide": False, "label": "", "harden": 0,
                    "behindNAT": "none", "maxBW": {}, "haif": True, "zone": 0, "vrf": 0, "vlan": 101}], "side": "lan"})
            c_deployment['modeIfs'].append({"devNum": "rtr5", "ifName": "lan1", "applianceIPs": [{"ip": (lab_credentials.get('ip_2860')),
                    "mask": 30, "wanNexthop": (lab_credentials.get('ip_2861')), "dhcp": False, "lanSide": False, "wanSide": True,
                    "label": self.wan_label_ids[2], "harden": 0, "behindNAT": "none", "maxBW": {"outbound": "4000"}, "haif": True,
			        "zone": 0, "vrf": 0, "vlan": 102}, {"ip": (lab_credentials.get('ip_2862')), "mask": 30, "wanNexthop": (lab_credentials.get('ip_2863')),
			        "dhcp": False, "lanSide": False, "wanSide": True, "label": self.wan_label_ids   [0], "harden": 0, "behindNAT": "none",
			        "maxBW": {"outbound": "4000"}, "haif": True, "zone": 0, "vrf": 0, "vlan": 103}], "side": "wan"})
            c_deployment["sysConfig"]['haSyncInfo'] = {"haSyncInterface": "lan1.164", "localIP": (lab_credentials.get('ip_2867')),
                                                       "peerIP": (lab_credentials.get('ip_2866')), "vlanMask": 30}

            postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % a_ne, a_deployment)
            postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % c_ne, c_deployment)
            postGmsRestSession(GmsRestURL.HAGROUPS, {"0": {"appliances": [{"nePk": "0.NE", "haIf": "lan1",
                                                                         "haSyncInfo": {"haSyncInterface": "lan1.164",
                                                                                        "localIP": (lab_credentials.get('ip_2866')),
                                                                                        "peerIP": (lab_credentials.get('ip_2867'))}},
                                                                        {"nePk": "1.NE", "haIf": "lan1",
                                                                         "haSyncInfo": {"haSyncInterface": "lan1.164",
                                                                                        "localIP": (lab_credentials.get('ip_2867')),
                                                                                        "peerIP": (lab_credentials.get('ip_2866'))}}],
                                                           "subnet": (lab_credentials.get('ip_2853') + "/24"), "mask": 30, "vlanStart": 100}})


            time.sleep(20)
        else:
            self.step.genStep("HA already configured.")

    def ConfigurePPOEinSP(self, sp_id, **kwargs):
        """

        """
        configure= kwargs.get("configure", True)
        intf_name = kwargs.get("intf_name", "ppp0")
        dns1 = kwargs.get("dns1", ("0.0.0.0"))
        dns2 = kwargs.get("dns2", ("0.0.0.0"))
        default_route = kwargs.get('default_route', False)
        interface = kwargs.get('interface')
        username = kwargs.get('username')
        pwd = kwargs.get('pwd')
        if configure:
            payload = {intf_name: {
                    "DNS2": dns1,
                    "DNS1": dns2,
                    "DEFAULTROUTE": default_route,
                    "PING": 0,
                    "CLAMPMSS": 1412,
                    "DEMAND": False,
                    "CONNECT_POLL": 2,
                    "UNIT": 0,
                    "ACNAME": "",
                    "PPPOE_TIMEOUT": 80,
                    "LINUX_PLUGIN": "/etc/ppp/plugins/rp-pppoe.so",
                    "ETH": interface,
                    "PASSWORD": pwd,
                    "CONNECT_TIMEOUT": 30,
                    "DNSTYPE": "NOCHANGE",
                    "RETRY_ON_FAILURE": True,
                    "FIREWALL": 0,
                    "PPPD_EXTRA": "",
                    "PEERDNS": False,
                    "PPPOE_EXTRA": "",
                    "SERVICENAME": "",
                    "SYNCHRONOUS": False,
                    "USERNAME": username,
                    "self": intf_name,
                    "LCP-INTERVAL": 20,
                    "LCP-FAILURE": 3
                }}
            result = postGmsRestSession(GmsRestURL.APPLIANCE_PPPOE % sp_id, payload)
            self.step.genInfo("POST response: {}".format(result))
            time.sleep(30)
        else:
            self.step.genStep("Unconfig/Delete PPP interface on the appliance via GMS ")
            result = deleteGmsRestSession(GmsRestURL.APPLIANCE_PPPOE_DEL % (sp_id, intf_name))
            self.step.genInfo("DEL response: {}".format(result))
            time.sleep(30)

    def update_deployment_with_pppoe(self, sp_id, interface):
        #self.get_deployment_data()
        json_data = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % sp_id)
        self.step.genStep("Configure PPP0 interface  in deploy page")
        for i in json_data["modeIfs"]:
            if i["ifName"] == interface:
                i["ifName"] = self.pppoe_name
                self.step.genInfo(i["applianceIPs"][0]["ip"])
                for j in i["applianceIPs"]:
                    j["ip"] = ""
                    j["wanNexthop"] = ""
                    j["mask"] = ""
                    j["dhcp"] = True
        response = postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % sp_id, json_data)
        self.step.genInfo("Post Response: {}".format(response))

    def verify_ppp_in_intf_page(self, sp_id, config=True, name=""):
        if not name:
            name = self.pppoe_name
        intf_page = getGmsRestSession(GmsRestURL.INTERFACESTATE_NEPK % sp_id)
        for interface in intf_page['ifInfo']:
            if config:
                if interface["ifname"] == name :
                    assert_true(interface["admin"])
                    assert_true(interface["oper"])
            else:
                assert_true(name not in interface["ifname"])

    def verify_ppp_in_route_page(self, sp, config=True, name=""):
        if not name:
            name = self.pppoe_name
        route_page = applianceGetBySp(RestURL.NETWORK_ROUTES, sp)
        for interface in route_page["mgmt"]:
            if config:
                if interface["ifname"] == name:
                    assert_true(interface["dynamic"])
                    assert_true(interface["active"])
            else:
                assert_true(name not in interface["ifname"])

    def verify_ppp_deploy_page(self, sp_id, config=True, name=""):
        if not name:
            name = self.pppoe_name
        dep_page = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % sp_id)
        for interface in dep_page["modeIfs"]:
            if interface["ifName"] == name:
                if config:
                    assert_true(interface["applianceIPs"][0]["ip"] != ("0.0.0.0"))
                else:
                    assert_true(interface["applianceIPs"][0]["ip"] == ("0.0.0.0"))

    def verifyPPPoE_virtual(self, sp_session, exp_state='UP', exp_cnt=1):
        self.step.genStep("Loop 10 times in every 15 seconds to show interface virtual")
        ips = []
        for num in range(0, 5):
            output = sp_session.execute('show interfaces virtual', timeout=180)
            state_cnt = output.count(exp_state)
            self.step.genInfo("Loop: %d, State: %s, Count/Expected: %d/%d" % (num + 1, exp_state, state_cnt, exp_cnt))
            if state_cnt == exp_cnt:
                ips = re.findall(r'Local IP:\s*?([0-9.]+)', output, re.M)
                break
            else:
                self.step.genInfo("Sleep 15 seconds and try again")
                time.sleep(15)
        self.step.genStep("Verify PPPoE interface IPs: %s" % ips)
        assert_equal(len(ips), exp_cnt)

    def VerifyRoutePolicyForHA(self, sp_session, sp_id, **kwargs):
        drop = kwargs.get("HA_drop", False)
        rtmap_name = kwargs.get('rtmap_name', "map1")
        label = kwargs.get("label", "INET1")
        self.step.genStep("Get the route-policy from GMS")
        tunnel_data = sp_session.execute("show tunnel brief")
        exp_tunnels = {}
        pattern = r"Tunnel Passthrough_" + label + "_ForHA\((\S+)\)"
        # exp_tunnels.append(re.findall(pattern, tunnel_data)[0])
        tunnel = re.findall(pattern, tunnel_data)
        exp_tunnels.update({label: tunnel})
        self.step.genInfo("Expected tunnel: {}".format(exp_tunnels))
        rtmap_data = sp_session.execute("show route-map {}".format(rtmap_name))
        pattern2 = r"(\d+)\smatch"
        priority = re.findall(pattern2, rtmap_data)[:2]
        rt_maps = getGmsRestSession(GmsRestURL.GMS_ROUTE_POLICY_GET % sp_id)
        self.step.genInfo("Route policy: \n{}".format(rt_maps))
        for prio in priority:
            if drop:
                if rt_maps['data'][rtmap_name]['prio'][prio]['set']['0']['tun_pri'] == "":
                    self.step.genStep("Verifying route-policy is dropped in the appliance {}".format(sp_id))
                    self.step.genInfo("Expected: drop_ena:True, Actual: drop_ena:{}"
                                      "".format(rt_maps['data'][rtmap_name]['prio'][prio]['set']['0']["drop_ena"]))
                    assert_true(rt_maps['data'][rtmap_name]['prio'][prio]['set']['0']["drop_ena"] is True)
            else:
                if rt_maps['data'][rtmap_name]['prio'][prio]['set']['0']['tun_pri'] == exp_tunnels[label][0]:
                    self.step.genStep("Verifying route-policy present in the appliance {}".format(sp_id))
                    assert_true(rt_maps['data'][rtmap_name]['prio'][prio]['set']['0']["drop_ena"] is False)

    def ConfigVRInterfaceFlap(self, vr_session, gigabit_eth=1, int_flap=''):
        self.step.genStep("On Cisco router flap(%s) the interface GigabitEthernet %s" % (int_flap, gigabit_eth))
        vr_session.execute("")
        vr_session.execute("conf t")
        vr_session.execute("interface GigabitEthernet %s" % gigabit_eth)
        if int_flap == 'shutdown':
            vr_session.execute("shutdown")
        else:
            vr_session.execute("no shutdown")
        vr_session.execute("end")
        vr_session.execute("write mem")
        time.sleep(15)
        ret = vr_session.execute("sh run int g1")
        self.step.genInfo(ret)

    def restoreInterfaces(self, spsessions, sps):
        """
        Restore interfaces on both appliances with init config
        spsessions: sessions for both appliances
        sp: nodes info for both appliances
        """
        for i,spsession in enumerate(spsessions):
            cmds = [x for x in sps[i]['init_script'].split('\r\n') if 'system router' in x]
            list(map(lambda x: spsession.execute('no system router rtr%s' % x), list(range(1,5))))
            list(map(lambda x: spsession.execute(x), cmds))
            spsession.execute('write memory')
        time.sleep(60)

    def uncofig_VR(self, vr, ip):
        self.step.genStep('Restore settings by removing ip pool on VR')
        vr['vr_sess'].execute("conf t")
        vr['vr_sess'].execute("no ip local pool %s" % ip)

    def configVRRPByRest(self, sps=[], exp_cfg={}):
        for sp, name in enumerate(sps):
            vrrp_data = []
            if exp_cfg != {}:
                for key in exp_cfg[str(sp)]:
                    exp_vrrp = exp_cfg[str(sp)][str(key)]
                    vrrp_tmp = {
                        "pkt_trace": False,
                        "adv_timer": exp_vrrp['adv_timer'],
                        "preempt": exp_vrrp['preempt'],
                        "holddown": 10,
                        "auth": exp_vrrp['auth'],
                        "desc": exp_vrrp['desc'],
                        "enable": exp_vrrp['enable'],
                        "priority": exp_vrrp['priority'],
                        "vipaddr": exp_vrrp['vipaddr'],
                        "interface": exp_vrrp['interface'],
                        "groupId": exp_vrrp['group_id']
                    }
                    vrrp_data.append(vrrp_tmp)
            self.step.genStep("Config VRRP on appliance %s By Rest" % name)
            self.step.genInfo("vrrp_data: %s" % vrrp_data)
            if self.vrrp_rest_type == 'gms':
                add_vrrp = postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_VRRP % self.nepks[sp], vrrp_data)
            else:
                add_vrrp = appliancePostBySp(RestURL.VRRP, vrrp_data, self.sps[sp])
            self.step.genInfo(add_vrrp)




