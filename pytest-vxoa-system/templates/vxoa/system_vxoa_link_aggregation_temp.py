import lab_credentials
import time

from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
import re
import json

class SystemLinkAggregationTemp(SystemVxoaVRFTemp, unittest.TestCase):
    def init(self):
        pass

    def setUp(self):
        self.vrf_init()
        self.testbed_name = ApMgmGlobals.getTestbed().name
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.sp1 = self.sps[0]
        self.sp2 = self.sps[1]
        self.ol_name = 'Catchall'
        self.zones = self.drive_data["all_zones"]
        self.interfaces = self.drive_data["appC_lan_interfaces"]
        if self.testbed_name == 'sqavlb':
            self.ol_tunnel = 'to_sqavlb-ecvd_Catchall'
            self.tg_client = createSpecificTgInfos([self.drive_data['tgs'][0]])[0]
            self.src_ip = self.tg_client['datapath_ip']
            self.tg_server = createSpecificTgInfos([self.drive_data['tgs'][1]])[0]
            self.dst_ip = self.tg_server['datapath_ip']
            self.src_ip1 = self.drive_data['tgsips'][1]
            self.dst_ip1 = self.drive_data['tgsips'][3]
            self.dnat_dest_ip1 = self.drive_data['dnat_dest_ip'][0]
            self.dnat_dest_ip2 = self.drive_data['dnat_dest_ip'][1]
            self.appliance_wan0_ip = self.tb_para["SP3_APPIP"]
            self.keyword = ""

        else:
            self.ol_tunnel = 'to_autolb-ecxlh_Catchall'
            self.tg_client = createSpecificTgInfos([self.drive_data['tgs_phy'][0]])[0]
            self.src_ip = self.tg_client['datapath_ip']
            self.tg_server = createSpecificTgInfos([self.drive_data['tgs_phy'][1]])[0]
            self.dst_ip = self.tg_server['datapath_ip']
            self.src_ip1 = self.drive_data['tgsips_phy'][1]
            self.dst_ip1 = self.drive_data['tgsips_phy'][3]
            self.dnat_dest_ip1 = self.drive_data['dnat_dest_ip_phy'][0]
            self.dnat_dest_ip2 = self.drive_data['dnat_dest_ip_phy'][1]
            self.appliance_wan0_ip = self.tb_para["SP1_APPIP"]
            self.keyword = "_phy"
        self.blan0_param = {
            'router_id': self.drive_data["blan0"+self.keyword][0],
            'ip': self.drive_data["blan0"+self.keyword][1],
            'portlist': ','.join(self.drive_data['blan0'+self.keyword][3:]),
            'wanNexthop': self.drive_data["blan0"+self.keyword][2],
        }
        self.bwan0_param = {
            'router_id': self.drive_data["bwan0"+self.keyword][0],
            'ip': self.drive_data["bwan0"+self.keyword][1],
            'portlist': ','.join(self.drive_data['bwan0'+self.keyword][3:-1]),
            'wanNexthop': self.drive_data["bwan0"+self.keyword][2],
            'label': self.drive_data["bwan0"+self.keyword][-1]
        }
        self.blan1_param = {
            'router_id': self.drive_data["blan1"+self.keyword][0],
            'ip': self.drive_data["blan1"+self.keyword][1],
            'portlist': ','.join(self.drive_data['blan1'+self.keyword][3:]),
            'wanNexthop': self.drive_data["blan1"+self.keyword][2],
        }
        self.bwan1_param = {
            'router_id': self.drive_data["bwan1"+self.keyword][0],
            'ip': self.drive_data["bwan1"+self.keyword][1],
            'portlist': ','.join(self.drive_data['bwan1'+self.keyword][3:-1]),
            'wanNexthop': self.drive_data["bwan1"+self.keyword][2],
            'label': self.drive_data["bwan1"+self.keyword][-1]
        }
        self.dep_params_bwan0 = {
            "appliance": self.sp1,
            "bwan0": [{
                "ip": self.bwan0_param['ip'],
                "bwan0": [{
                    "label": self.bwan0_param['label'],
                    "vrf": 'Default',
                    "zone": 'Default'}]}]}
        self.dep_params_blan0 = {
            "appliance": self.sp1,
            "blan0": [{
                "ip": self.blan0_param['ip']}]}
        self.dep_params_bwan1 = {
            "appliance": self.sp1,
            "bwan1": [{
                "ip": self.bwan1_param['ip'],
                "bwan1": [{
                    "label": self.bwan1_param['label'],
                    "vrf": 'Default',
                    "zone": 'Default'}]}]}
        self.dep_params_blan1 = {
            "appliance": self.sp1,
            "blan1": [{
                "ip": self.blan1_param['ip']}]}


        self.biodetail = {'name': "Catchall",
                          "useBackupOnBrownout": True, 'brownoutThresholds': {'loss': 0.0, 'jitter': 0, 'latency': 0},
                          'wanPorts': {"primary": ['1'], "backup": []},
                          'boostTraffic': True,
                          'bondingPolicy': 1,
                          'zoneId': 0,
                          'overlayFallbackOption': '1',
                          'internetPolicy': {"policyList": ["backhaul_via_overlay"]},
                          'match': {
                              "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}

        self.init()

    def AddChannelGroup(self, channel_group=None, portlist=None, mtu=1500, channel_group_data=None, sp=None):
        if sp is None:
            sp=self.sps[0]
        self.step.genInfo("Configuring Channel Group on appliance %s" % sp['name'])
        if channel_group_data is None:
            channel_group_data = self.getChannelGroup(sp)
        channel_group_data[channel_group] = {
            "self": channel_group,
            "mtu": mtu,
            "portlist": portlist,
            'lacp_rate': 'slow',
            'lacp_sys_prio': 65535,
            'mode': 2
        }
        appliancePostBySp(RestURL.LINK_AGGREGATION, channel_group_data, sp)
        self.step.genInfo("Configuring Channel Group Completed on appliance %s" % sp['name'])
        self.step.genInfo("Waiting for 5 secs")
        time.sleep(5)

    def deleteChannelGroup(self, sp=None, channel_group=None):
        if sp is None:
            sp=self.sps[0]
        if channel_group is None:
            resp = {}
        else:
            resp = self.getChannelGroup(sp)
            if channel_group not in resp:
                return
            resp.pop(channel_group)
        self.AddChannelGroup(channel_group_data=resp, sp=sp)

    def getChannelGroup(self, sp=None):
        if sp is None:
            sp=self.sps[0]
        self.step.genInfo("Retrieving Channel Groups on appliance %s" % sp['name'])
        resp = applianceGetBySp(RestURL.LINK_AGGREGATION, sp)
        return resp

    def getDeploymentConfiguration(self, sp=None):
        if sp is None:
            sp = self.sps[0]
        self.step.genInfo("Retrieving Deployment Configuration on appliance %s" % sp['name'])
        resp = applianceGetBySp(RestURL.DEPLOYMENT, sp)
        return resp

    def getInterfaces(self, sp=None):
        if sp is None:
            sp = self.sps[0]
        self.step.genInfo("Retrieving Network Interfaces on appliance %s" % sp['name'])
        resp = applianceGetBySp(RestURL.NETWORK_INTERFACES, sp)
        return resp

    def configurePassthroughUnshaped(self):
        self.step.genStep("Delete all unuseful route policies")
        for spsession in self.allspsessions:
            deleteRoutePolicies(spsession)
        self.step.genStep("Add a new higher priority route policy Set Action to Pass-through-Unshaped")
        cmds = ["route-map map1 10 match protocol ip any any",
                "route-map map1 10 set pass-through unshaped"]
        for spsession in self.allspsessions:
            for cmd in cmds:
                spsession.execute(cmd)
        return

    def verifyTunnelsUpCount(self, spsessions, max_tun, loops=30, interval=15, passthroughinclude=False):
        # Verify tunnels are created and up - active
        # The number of "Up - Active" should be equal to the number of tunnels
        self.step.genStep("Verify tunnels are created and up/active.")
        for sess in spsessions:
            enough_tunnels = False
            for i in range(loops):
                sess.execute("no cli session paging enable")
                response = sess.execute("show tunnel summary")
                count1 = response.count("Up - Active")
                count2 = response.count(("0.0.0.0"))
                if passthroughinclude:
                    count = count1
                    logging.info("%s tunnels are created and up/active." % count)
                else:
                    count = count1 - count2
                    if count > 0:
                        logging.info("%s tunnels are created and up/active except passThrough tunnels." % count)
                    else:
                        logging.info("0 tunnels are created and up/active.")
                if count >= max_tun:
                    enough_tunnels = True
                    break
                time.sleep(interval)
            assert_true(enough_tunnels, "Expected number of up tunnels are not setup.")

    def down_interface(self, sp, interface):
        cmd = "interface %s shutdown" % interface
        self.spsession[sp['name']].execute(cmd)

    def up_interface(self, sp, interface):
        cmd = "no interface %s shutdown" % interface
        self.spsession[sp['name']].execute(cmd)

    def getInterfacestatus(self,sp, interface):
        resp = applianceGetBySp(RestURL.NETWORK_INTERFACES, sp)
        interfaces_info = resp['ifInfo']
        for interface_info in interfaces_info:
            if interface_info['ifname'] == interface:
                return interface_info['oper']
        return False


    def restore_deployment(self, sp=None):
        if sp is None:
            sp = self.sps[0]
        self.AddChannelGroup(channel_group_data=self.orig_channelgroup)
        appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deployment, sp)
        # init_commands_list = sp['init_script']
        # self.cmds = filter(lambda x: 'system router' in x or 'system bonding interface' in x, sp['init_script'].split('\r\n'))
        # map(lambda x: self.spsession[sp['name']].execute(x), self.cmds)

    def configureDHCPServer(self, sp, interface, ipstart='130', ipend='135', dns=(lab_credentials.get('ip_0385')), maxlease='14400', defaultlease='3600'):
        json_data = applianceGetBySp(RestURL.DEPLOYMENT, sp)
        for dev in json_data['modeIfs']:
            if dev['ifName'] == interface:
                lanIP = dev['applianceIPs'][0]['ip']
                dev['applianceIPs'][0]['dhcpd'] = {
                    "type": "server",
                    "server": {
                        "prefix": '.'.join(re.split(r'\.', lanIP)[0:3]) + ".0/24",
                        "mask": "24",
                        "startOffset": "0",
                        "endOffset": "0",
                        "ipStart": '.'.join(re.split(r'\.', lanIP)[0:3]) + "." + ipstart,
                        "ipEnd": '.'.join(re.split(r'\.', lanIP)[0:3]) + "." + ipend,
                        "ipRange": [],
                        "defGwEnable": False,
                        "gw": [lanIP],
                        "dns": [dns],
                        "ntpd": [],
                        "netbios": [],
                        "netbiosNodeType": "B",
                        "maxLease": maxlease,
                        "defaultLease": defaultlease,
                        "options": {},
                        "host": {},
                        "ip_range": {},
                        "failover": False
                    },
                    "relay": {
                        "dhcpserver": [],
                        "option82": False,
                        "option82_policy": "append"
                    }
                }
        self.step.genInfo(json_data)
        validate = appliancePostBySp(RestURL.DEPLOYMENT_VALIDATE, json_data, sp)
        self.step.genInfo("%s" % validate)
        assert_true(not validate['err'])
        ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, sp)
        self.step.genInfo(ret)

    def verifyDHCPRequestPackage(self, tg, tg_interface):
        self.step.genStep("Verify DHCP Server functionality: Discover,Offer,Request,Ack")
        self.step.genStep("Initiate DHCP Discover request")
        tg['tgsess'].execute('cd /root/dhtest')
        tg['tgsess'].execute('killall dhtest')
        self.step.genInfo('./dhtest -m %s -i %s' % (self.act_mac, tg_interface))
        response = tg['tgsess'].execute('./dhtest -m %s -i %s' % (self.act_mac, tg_interface))
        self.step.genInfo(response)
        tg['tgsess'].execute('killall dhtest')
        time.sleep(5)
        acquired_ip = re.findall(r'Acquired IP: (.*)', response)[0].strip()
        response = ' '.join(response.split('\n'))
        assert('DHCP discover sent	 - Client MAC : %s' % self.act_mac in response)
        assert('DHCP offer received	 - Offered IP : %s' % acquired_ip in response)
        assert('DHCP request sent	 - Client MAC : %s' % self.act_mac in response)
        assert('DHCP ack received	 - Acquired IP: %s' % acquired_ip in response)
        acquired_ip_prefix = '.'.join(re.split(r'\.', acquired_ip)[0:3])
        acquired_ip_host = re.split(r'\.', acquired_ip)[3]
        assert_equal(acquired_ip_prefix, '.'.join(re.split(r'\.', self.ip_prefix)[0:3]))
        assert(int(self.ipstart_host) <= int(acquired_ip_host) <= int(self.ipend_host))
        # Release the ip address
        response = tg['tgsess'].execute('./dhtest -m %s -i %s -r' % (self.act_mac, tg_interface))

    def configureDHCPRelay(self, sp, interface, dhcp_relay):
        json_data = applianceGetBySp(RestURL.DEPLOYMENT, sp)
        for dev in json_data['modeIfs']:
            if dev['ifName'] == interface:
                lanIP = dev['applianceIPs'][0]['ip']
                dev['applianceIPs'][0]['dhcpd'] = {
                    "type": "relay",
                    "server": {
                        "prefix": "",
                        "mask": "",
                        "startOffset": "0",
                        "endOffset": "0",
                        "ipStart": '',
                        "ipEnd": '',
                        "ipRange": [],
                        "defGwEnable": False,
                        "gw": [],
                        "dns": [],
                        "ntpd": [],
                        "netbios": [],
                        "netbiosNodeType": "B",
                        "maxLease": '',
                        "defaultLease": '',
                        "options": {},
                        "host": {},
                        "ip_range": {},
                        "failover": False
                    },
                    "relay": {
                        "dhcpserver": [dhcp_relay],
                        "option82": False,
                        "option82_policy": "append"
                    }
                }
        self.step.genInfo(json_data)
        validate = appliancePostBySp(RestURL.DEPLOYMENT_VALIDATE, json_data, sp)
        self.step.genInfo("%s" % validate)
        assert_true(not validate['err'])
        ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, sp)
        self.step.genInfo(ret)

    def startDHCPserverOnTG(self, tg):
        self.step.genStep("Starting DHCP server on TG")
        tg['tgsess'].execute('systemctl restart dhcpd')
        resp = tg['tgsess'].execute('ps ax | grep dhcp')
        assert_true('/usr/sbin/dhcpd -f -cf /etc/dhcp/dhcpd.conf' in ' '.join(resp.split('\r\n')))

    def verifyDHCPProcessOnAppliance(self, sp):
        self.step.genStep("Verify that DHCP Server process is started")
        applianceCliToShell(self.spsession[sp['name']])
        ret = self.spsession[sp['name']].execute(" ps -ef | grep dhcpd")
        applianceShellToCli(self.spsession[sp['name']])
        assert_true("/usr/sbin/dhcpd -d -lf /var/opt/tms/dhcpd/dhcpd.leases %s" % self.sp_int in ret)

    def configureOSPFonTG(self, tg):
        tg['tgsess'].execute('systemctl restart ospfd')
        resp = tg['tgsess'].execute('ps ax | grep ospf')
        assert_true('/usr/sbin/ospfd' in ' '.join(resp.split('\r\n')))

    def configureOSPF(self, sp, routerID=(lab_credentials.get('ip_0149')), vrf_id='0'):
        json_data = {"enable": True, "routerId": (lab_credentials.get('ip_0149')), "redistMapToOSPF": "default_rtmap_to_ospf"}
        ret = appliancePostBySp(RestURL.VRF_OSPF_CONFIG_SYSTEM % vrf_id, json_data, sp)
        self.step.genInfo(ret)

    def clearOSPFconfig(self, sp, vrf_id='0'):
        json_data = {"enable": False, "routerId": (lab_credentials.get('ip_0149')), "redistMapToOSPF": "default_rtmap_to_ospf"}
        ret = appliancePostBySp(RestURL.VRF_OSPF_CONFIG_SYSTEM % vrf_id, json_data, sp)
        self.step.genInfo(ret)

    def configureOSPFinterface(self, sp, interface, vrf_id="0"):
        json_data = {interface: {"self": interface, "cost": 1, "area": ("0.0.0.0"), "priority": 1, "transmitDelay": 1,
                   "retransmitInterval": 4, "helloInterval": 10, "deadInterval": 40, "authType": "None",
                   "adminStatus": True}}
        ret = appliancePostBySp(RestURL.VRF_OSPF_CONFIG_INTF % vrf_id, json_data, sp)
        self.step.genInfo(ret)

    def clearConfiguredOSPFinterfaces(self, sp, vrf_id="0"):
        json_data = {}
        ret = appliancePostBySp(RestURL.VRF_OSPF_CONFIG_INTF % vrf_id, json_data, sp)
        self.step.genInfo(ret)

    def verifyOSPFNeighbour(self, sp, vrf_id='0'):
        json_data = applianceGetBySp(RestURL.VRF_OSPF_NEIGHBOR_STATE % vrf_id, sp)
        self.step.genInfo(json_data)
        assert_true(json_data['neighborState'][0]['neighbor_state'] == 'Full')

    def configureBGPonTG(self, tg):
        tg['tgsess'].execute('systemctl restart bgpd')
        resp = tg['tgsess'].execute('ps ax | grep bgp')
        assert_true('/usr/sbin/bgpd' in ' '.join(resp.split('\r\n')))

    def configureBGP(self, sp, routerID=(lab_credentials.get('ip_0149')), vrf_id='0'):
        json_data = {"enable":True,"asn":2,"rtr_id":(lab_credentials.get('ip_0149')),"graceful_restart_en":False,"max_restart_time":120,"stale_path_time":150,"remote_as_path_advertise":False}
        ret = appliancePostBySp(RestURL.VRF_BGP_CONFIG % vrf_id, json_data, sp)
        self.step.genInfo(ret)

    def configureBGPNeighbour(self, sp, interface, neighbour_ip, asn='2', vrf_id='0'):
        json_data = {neighbour_ip:{"self":neighbour_ip,"remote_as":asn,"type":"Branch","next_hop_self":False,"password":"","enable":True,"ka":30,"hold":90,"lcl_interface":interface,"rtmap_inbound":"default_rtmap_bgp_inbound_br","rtmap_outbound":"default_rtmap_bgp_outbound_br"}}
        ret = appliancePostBySp(RestURL.VRF_BGP_CONFIG_NEIGHBOR % vrf_id, json_data, sp)
        self.step.genInfo(ret)

    def verifyBGPNeighbourState(self, sp, vrf_id='0'):
        json_data = applianceGetBySp(RestURL.VRF_BGP_STATE % vrf_id, sp)
        assert_true(json_data['neighbor']['neighborState'][0]['peer_state_str'] == 'Established')

    def clearConfiguredBGPNeighbour(self, sp, vrf_id='0'):
        json_data = {}
        ret = appliancePostBySp(RestURL.VRF_BGP_CONFIG_NEIGHBOR % vrf_id, json_data, sp)
        self.step.genInfo(ret)

    def clearBGPconfig(self, sp, vrf_id='0'):
        json_data = {"enable":False,"asn":2,"rtr_id":(lab_credentials.get('ip_0149')),"graceful_restart_en":False,
                     "max_restart_time":120,"stale_path_time":150,"remote_as_path_advertise":False}
        ret = appliancePostBySp(RestURL.VRF_BGP_CONFIG % vrf_id, json_data, sp)
        self.step.genInfo(ret)

    def vxoalinkaggregationvalidation(self):
        self.sendallTraffic(src=self.tg_client['name'], dst=self.tg_server['name'], src_ip=self.src_ip, dst_ip=self.dst_ip, tcp_ports=[2345], ping=False, tcp_traffic_duration=500)
        self.step.genInfo("Waiting for 15 secs")
        time.sleep(15)
        assert_true(self.verifyFlowDetail(src_ip=self.src_ip, dst_ip=self.dst_ip, sp=self.sp1, port=2345, multiple_details=True, expected_flow_details=self.expected_tcp_flow_details))
        self.abortTraffic()

        self.sendallTraffic(src=self.tg_client['name'], dst=self.tg_server['name'], src_ip=self.src_ip, dst_ip=self.dst_ip, ping=False, udp_ports=[2345], udp_traffic_duration=500)
        self.step.genInfo("Waiting for 15 secs")
        time.sleep(15)

        assert_true(self.verifyFlowDetail(src_ip=self.src_ip, dst_ip=self.dst_ip, sp=self.sp1, port=2345, multiple_details=True, expected_flow_details=self.expected_udp_flow_details))
        self.abortTraffic()

        self.sendallTraffic(src=self.tg_client['name'], dst=self.tg_server['name'], src_ip=self.src_ip, dst_ip=self.dst_ip)
        self.step.genInfo("Waiting for 15 secs")
        time.sleep(15)
        assert_true(self.verifyFlowDetail(src_ip=self.src_ip, dst_ip=self.dst_ip, sp=self.sp1, port=0, multiple_details=True, expected_flow_details=self.expected_icmp_flow_details))
        self.abortTraffic()

    def getMgmtServices(self, applianceName):
        """
        Get Mgmt Services
        """
        nepk = self.getApplianceID(applianceName)
        results = getGmsRestSession(GmsRestURL.MGMT_SERVICES % nepk)
        return results

    def updateMGMTServices(self, appliance, **kwargs):
        ###
        # updateMGMTServices(applianceName, sshd="lan0", node="mgmt0")
        ###
        self.step.genStep('Configure source interface for management services.')
        applianceName = appliance['name']
        mgmt_config = self.getMgmtServices(applianceName)
        nepk = self.getApplianceID(applianceName)
        for service, srcinterface in list(kwargs.items()):
            if service in ["netflowd", "node", "ntpd", "snmpd", "sshd", "syslogd", "dhcrelay"]:
                mgmt_config[service].update({"srcinf": srcinterface})
            else:
                assert_false(True, "management service not identified" )
        self.step.genInfo(mgmt_config)
        postGmsRestSession(GmsRestURL.MGMT_SERVICES % nepk, mgmt_config)
        time.sleep(10)

    def delete_interfaces_with_specific_ports(self, sp, ports):
        channel_group_data = self.getChannelGroup(sp)
        for channel_group in list(channel_group_data.keys()):
            for port in ports:
                if port in channel_group_data[channel_group]['portlist'].split(','):
                    self.del_interface(sp, channel_group)
                    channel_group_data.pop(channel_group)
                    break
        self.AddChannelGroup(channel_group_data=channel_group_data, sp=sp)

    def tearDown(self):
        self.abortTraffic()
        self.step.genStep("Delete configured route policies")
        for spsession in self.allspsessions:
            deleteRoutePolicies(spsession)
