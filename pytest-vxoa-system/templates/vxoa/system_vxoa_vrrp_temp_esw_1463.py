import lab_credentials
import ipaddress

from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_temp import SystemVxoaTemp
import session
import time
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp

class SystemVxoaVRRPTempESW1463(SystemVxoaVRFTemp,SystemVxoaTemp, FlowsHelpers):
    """
    Steps of this template:
    1.Config VRRP
    2.Verify VRRP Configuration
    3.Verify VRRP Statte
    4.Modify VRRP Params
    5.Verify VRRP Behavior

    author: vikas
    """

    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.gmsrest = GmsRest()
        # Appliances Info
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        # nePk
        a_ne = [x for x in appliances if x['hostName'].endswith('a')][0]['id']
        b_ne = [x for x in appliances if x['hostName'].endswith('b')][0]['id']
        self.sp_nepk = [a_ne, b_ne]
        self.sps =GmsTestGlobals().getTestbed().SPs()
        # SP session
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        ''' 
        This will be used if we want to use REST API from an appliance or orchestrator, By default we will use 
        appliance REST API's
        '''
        self.vrrp_rest_type = 'vxoa'

        # TG connected in Vip side
        self.tgs_name = ['tga']
        self.tgs = createSpecificTgInfos(self.tgs_name, 'full')[0]

        self.master_prirority = self.drive_data['priority'][0]
        self.backup_prirority = self.drive_data['priority'][1]
        self.dep_interfaces = self.drive_data['dep_interfaces']
        self.dep_labels = self.drive_data['dep_labels']
        self.dep_fwmodes = self.drive_data['dep_fwmodes']
        self.dep_zones = self.drive_data['dep_zones']
        self.all_zones = self.drive_data['all_zones']
        self.all_segments = self.drive_data['all_segments']
        self.all_lan_labels = self.drive_data['all_lan_labels']
        self.all_wan_labels = self.drive_data['all_wan_labels']
        self.beyond9600 = compareApplianceVersion(self.spsessions[1], (lab_credentials.get('ip_0444')))

    def configVRRP(self, exp_cfg={}):
        for sp, name in enumerate(self.sp_names):
            self.step.genStep("Config VRRP on appliance %s By CLI" % name)
            self.deleteVRRP(sp)
            self.addVRRP(sp, exp_cfg)

    def deleteVRRP(self, sp=0):
        self.step.genStep(f"Delete all existing VRRP configuration on {self.sps[sp]['name']}.")
        self.spsessions[sp].execute('no cli session paging enable')
        output = self.spsessions[sp].execute('show vrrp brief')
        lines = output.split("\r\n")
        lines_count = len(lines)
        for j in range(lines_count):
            row = lines[j].strip().split()
            if row[0] != "show" and row[0] != "Intf" and row[0] != "%":
                self.spsessions[sp].execute('no interface %s vrrp %s' % (row[0], row[1]))
        self.spsessions[sp].execute('wr m')

    def addVRRP(self, sp=0, vipaddr=None,interface='lan0',group_id=10,priority=None,adv_timer=1,enable='Up',
                preempt=True,auth='',desc='vrrp config'):
        self.step.genStep('Add VRRP by CLI on %s.' % self.sps[sp]['name'])
        v_if_id = "interface %s vrrp %s" % (interface, group_id)
        self.spsessions[sp].execute('%s ip %s' % (v_if_id, vipaddr))
        self.spsessions[sp].execute('%s timers advertise %s' % (v_if_id, adv_timer))
        self.spsessions[sp].execute('%s priority %s' % (v_if_id, priority))
        self.spsessions[sp].execute('%s %s preempt' % ('no' if not preempt else '', v_if_id))
        self.spsessions[sp].execute('%s authentication %s' % (v_if_id, auth))
        self.spsessions[sp].execute('%s description %s' % (v_if_id, desc))
        self.spsessions[sp].execute('%s admin %s' % (v_if_id, str(enable).lower()))
        self.spsessions[sp].execute('wr m')
        time.sleep(5)

    def configVRRPByRest(self, sp=0,vipaddr=None,interface='lan0',group_id=10,priority=None,adv_timer=1,enable='Up',preempt=True,auth='',desc='vrrp config',tracker=False,ipv6=False):
        self.step.genStep(f"Config VRRP on appliance {self.sps[sp]['name']} By Rest")
        vrrp_data = []
        vrrp_tmp = {
                    "pkt_trace": False,
                    "adv_timer": adv_timer,
                    "preempt": preempt,
                    "holddown": 60,
                    "auth": auth,
                    "desc": desc,
                    "enable": enable,
                    "priority": priority,
                    "vipaddr": vipaddr,
                    "interface": interface,
                    "groupId": group_id
                }
        if ipv6:
            self.step.genInfo(f"ipv6 flag value is {ipv6} ,Configuring IPv6 VRRP, adding version param with value 3 to vrrp config ")
            vrrp_tmp['version'] = 3

        vrrp_data.append(vrrp_tmp)
        self.step.genInfo("vrrp_data: %s" % vrrp_data)
        if self.vrrp_rest_type == 'gms':
            if self.beyond9600:
                self.step.genStep(f"beyond 9.6 version detected, adding tracker param value as {tracker} to vrrp config")
                vrrp_data.pop()
                vrrp_tmp['tracker'] = tracker
                vrrp_data.append(vrrp_tmp)
                self.step.genInfo("new vrrp_data with tracker: %s" % vrrp_data)
            add_vrrp = postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_VRRP % self.sp_nepk[sp], vrrp_data)
        else:
            add_vrrp = appliancePostBySp(RestURL.VRRP, vrrp_data, self.sps[sp])
        self.step.genInfo(add_vrrp)

    def getVRRPByRest(self, sp=0):
        if self.vrrp_rest_type == 'gms':
            get_vrrp = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_VRRP % self.sp_nepk[sp])
        else:
            get_vrrp = applianceGetBySp(RestURL.VRRP, self.sps[sp])
        self.step.genInfo(get_vrrp)
        return get_vrrp

    def verifyVRRPConfigByRest(self,sp=0,vipaddr=None,interface='lan0',group_id=10,priority=None,adv_timer=1,
                               enable='Up',preempt=True,auth='',desc='vrrp config',tracker=False,ipv6=False):

        exp_config = (f"vipaddr : {vipaddr} \n interface : {interface} \n group_id : {group_id} \n priority : "
                      f"{priority} \n adv_timer : {adv_timer} \n enable : {enable} \n preempt : {preempt} \n auth : {auth}")
        if self.beyond9600:
            exp_config = exp_config + f" \n tracker : {tracker}"
        if ipv6:
            exp_config = exp_config + f" \n version : 3"

        self.step.genInfo(f"Expected VRRP configuration as below: \n{exp_config}")

        self.step.genStep(f"Verify VRRP configuration on appliance {self.sps[sp]['name']} by REST API")
        vrrp_rest = self.getVRRPByRest(sp)
        for num, act_vrrp in enumerate(vrrp_rest):
                if int(act_vrrp['groupId']) == int(group_id):
                        assert_equal(str(act_vrrp['interface']), str(interface))
                        assert_equal(str(act_vrrp['enable']).lower(), str(enable).lower())
                        assert_equal(str(act_vrrp['vipaddr']), str(vipaddr))
                        assert_equal(str(act_vrrp['adv_timer']), str(adv_timer))
                        assert_equal(str(act_vrrp['priority']), str(priority))
                        assert_equal(str(act_vrrp['preempt']),  str(preempt))
                        assert_equal(str(act_vrrp['auth']), str(auth))
                        assert_equal(str(act_vrrp['desc']), str(desc))
                        if ipv6:
                            assert_equal(str(act_vrrp['version']), '3')
                        if self.beyond9600:
                            self.step.genStep(
                                f"beyond 9.6 version detected, checking tracker param value to be  {tracker} in vrrp config")
                            assert_equal(str(act_vrrp['tracker']), str(tracker))

    def getVRRPConfig(self, sp=0, if_name='lan0', group_id=10):
        self.spsessions[sp].execute("no cli session paging enable", timeout=60)
        applianceCliToShell(self.spsessions[sp])
        v_cmd = "sc sh run | grep 'interface %s vrrp %s'" % (if_name, group_id)
        ret_vrrp_cli = self.spsessions[sp].execute(v_cmd, timeout=200)
        applianceShellToCli(self.spsessions[sp])
        logging.info("ret_vrrp_cli: %s" % ret_vrrp_cli)
        return ret_vrrp_cli

    def verifyVRRPConfig(self, exp_cfg={}):
        self.step.genStep("Expected VRRP configuration as below:")
        self.step.genInfo(exp_cfg)
        for sp, name in enumerate(self.sp_names):
            self.step.genStep("Verify VRRP configuration on appliance %s by CLI" % name)
            self.spsessions[sp].execute("no cli session paging enable", timeout=60)
            ret_show_run = self.spsessions[sp].execute("sh run", timeout=200)
            for key in exp_cfg[str(sp)]:
                exp_vrrp = exp_cfg[str(sp)][str(key)]
                v_if_id = "interface %s vrrp %s" % (exp_vrrp['interface'], exp_vrrp['group_id'])
                v_cli = [
                    '%s ip %s' % (v_if_id, exp_vrrp['vipaddr']),
                    '%s timers advertise %s' % (v_if_id, exp_vrrp['adv_timer']),
                    '%s priority %s' % (v_if_id, exp_vrrp['priority']),
                    '%s %s preempt' % ('no' if not exp_vrrp['preempt'] else '', v_if_id),
                    # '%s authentication %s' % (v_if_id, exp_vrrp['auth']),
                    '%s description %s' % (v_if_id, exp_vrrp['desc']),
                    '%s admin %s' % (v_if_id, exp_vrrp['enable'].lower())
                ]
                list(map(lambda x: assert_true(str(x).strip() in ret_show_run), v_cli))

    def verifyVRRPParams(self, exp_cfg={}):
        # verify by reset
        self.verifyVRRPConfigByRest(exp_cfg)
        # verify by cli
        self.verifyVRRPConfig(exp_cfg)

    def rebootAppliance(self, appliances=[] , wait_time=180):
        for sess in appliances:
                sess.execute_async("reboot")
        self.step.genInfo("Waiting %s sec for appliances to reboot" % str(wait_time))
        time.sleep(wait_time)

    def restoreVRRP(self, sp=0):
        self.step.genStep('Restore VRRP configurstion for appliance: %s' % self.sp_names[sp])
        # Remove
        self.deleteVRRP(sp)
        # And then restore config
        sp_db_init = self.sps[sp]['init_script'].split('\r\n')
        cmds = [x for x in sp_db_init if 'vrrp' in x]
        list(map(lambda x: self.spsessions[sp].execute(x), cmds))
        self.spsessions[sp].execute('wr m')
        time.sleep(30)

    def configHA(self):
        self.step.genStep("Configure Edge HA")
        json_data = '''{
                          "0": {
                            "appliances": [
                              {
                                "nePk": "%s",
                                "haIf": "%s",
                                "haSyncInfo": {
                                  "haSyncInterface": "%s",
                                  "localIP": "%s",
                                  "peerIP": "%s"
                                }
                              },
                              {
                                "nePk": "%s",
                                "haIf": "%s",
                                "haSyncInfo": {
                                  "haSyncInterface": "%s",
                                  "localIP": "%s",
                                  "peerIP": "%s"
                                }
                              }
                            ],
                            "subnet": "%s",
                            "mask": %s,
                            "vlanStart": %s
                                }
                        }''' % (self.sp_nepk[0], self.ha_link, self.haSyncInterface, self.ha_localIP,
                                self.ha_peerIP, self.sp_nepk[1], self.ha_link, self.haSyncInterface,
                                self.ha_peerIP, self.ha_localIP, self.ha_subnet, self.ha_mask, self.ha_vlanStart)
        json_data = json.loads(json_data)
        self.createHAgroup(appliance1=self.sps[0]['name'], appliance2=self.sps[1]['name'], HAdetail=json_data)

    def verify_flows(self, expected=1, ports=['0'], sp=None, src_ip=None,
                              dst_ip=None, index=0 , expected_flow_data=None):
        self.step.genStep("Verify Flow details")
        self.verifyFlowsCount(expected=expected, ports=ports, sp=sp, src_ip=src_ip,
                              dst_ip=dst_ip)
        if expected != 0:
            actual_flow_details = self.getFlowDetailRest(port=ports, index=index, src_ip=src_ip,
                                                       dst_ip=dst_ip, sp=sp)

            self.step.genStep("Compare Flow Details")
            assert expected_flow_data is not None, "Please provide valid expected data"
            assert actual_flow_details is not None, "Please provide valid actual data"

            for i in expected_flow_data:
                key_list = list(i.values())
                assert_true(i['value'] in actual_flow_details[key_list[0]][key_list[1]][key_list[2]],
                            f"Flow detail {i['value']} not found")
                self.step.genInfo(f"Flow detail {i['flow_field']} : {i['value']} found")

    def send_traffic(self,src_sess=None, dst_ip=None):
        self.step.genStep(f"Send ping traffic from {src_sess.session['name']} to {dst_ip}")
        self.traffic_src_sess = src_sess
        self.traffic_src_sess.execute(f"nohup ping {dst_ip} &")

    def get_network_address(self,ip, mask):
        network = ipaddress.IPv4Network(ip + '/' + mask, strict=False)
        return str(network.network_address)

    def del_security_policies(self,src_seg='Default',dst_seg='Default'):
        policy_data = {"data": {"map1": {}}, "settings": {"map1": {"logging": {"imp_fw_drop": 2}}},
                       "options": {"merge": False, "templateApply": False}}
        src_seg_id = self.get_segment_id(src_seg)
        dst_seg_id = self.get_segment_id(dst_seg)
        map = str(src_seg_id) + "_" + str(dst_seg_id)
        postGmsRestSession(GmsRestURL.VRF_SECURITY_POLICY_MAP % map, policy_data)
        self.step.genInfo("Waiting for security policies to get deleted")
        time.sleep(45)
    '''
    self.step.genStep("Add DNAT Rule")
        self.addIntersegment_DNAT(src_segment="Default", dst_segment=self.segment[0], dst_ip=self.ecvb_lan0_subnet)
        self.addIntersegment_DNAT(src_segment=self.segment[0], dst_segment="Default", dst_ip=self.ecva_lan0_subnet)

        self.step.genStep("Add firewall Zone Policies")
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone="Default",
                                   src_segment="Default", dst_segment="Red", action="allow")
        time.sleep(30)
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone="Default",
                                   src_segment="Red", dst_segment="Default", action="allow")
    '''

    def update_vlan_id(self,sp=None,interface='lan0',vlan_id=None):
        self.step.genInfo(f"Updating Vlan id for {interface} interface with Vlan id {vlan_id} on {sp['name']} "
                          f"appliance")
        dep_profile = applianceGetBySp(RestURL.DEPLOYMENT, sp)
        for i in dep_profile['modeIfs'] :
            if i['ifName'] == interface:
                i['applianceIPs'][0].update({'vlan':vlan_id})
        appliancePostBySp(RestURL.DEPLOYMENT, dep_profile, sp)

    def send_traffic_vrrp_convergence(self,src_sess=None, dst_ip=None):
        self.step.genStep(f"Send ping traffic from {src_sess.session['name']} to {dst_ip}")
        filename = "vrrp_TE_1451_esw_1317.txt"

        cmd_list = ['pwd', 'ls -l | grep '+filename, 'cat '+filename,'> '+filename, 'cat '+filename]
        for cmd in cmd_list:
            result = src_sess.execute(cmd)
            self.step.genInfo(f"Command: {cmd} \nResult: {result}")
            self.step.genInfo("-" * 50)

        time.sleep(2)

        assert_true("ping" not in src_sess.execute("cat "+filename), "log file is not clear ,please check.")

        self.step.genInfo("Starting ping command on TG")
        ping_cmd = f"nohup ping -i 1 {dst_ip} > "+filename+" 2>&1 &"
        src_sess.execute(ping_cmd)

    def abortTraffic_vrrp_convergence(self,src_sess=None):
        self.step.genStep("Abort traffic")
        filename = "vrrp_TE_1451_esw_1317.txt"
        result = src_sess.execute('killall -2 ping')
        self.step.genInfo(result)
        time.sleep(5)
        result = src_sess.execute('cat  '+filename)
        self.step.genInfo(result)

    def abortTraffic_teardown(self,src_sess=None):
        self.step.genStep("Abort traffic")
        filename = "vrrp_TE_1451_esw_1317.txt"
        result = src_sess.execute('killall -2 ping')
        self.step.genInfo(result)
        time.sleep(5)
        result = src_sess.execute('cat  '+filename)
        self.step.genInfo(result)
        result2 = src_sess.execute('> '+filename)
        self.step.genInfo(result2)
        time.sleep(2)
        result3 = src_sess.execute('cat  '+filename)
        self.step.genInfo(result3)

    def getPingStats_vrrp_convergence(self,src_sess=None):
        self.step.genStep("Get Ping traffic Stats")
        filename = "vrrp_TE_1451_esw_1317.txt"
        result = src_sess.execute('cat  '+filename)
        return result

    def tracker_cli_config_vrrp_convergence(self, sp, vrrp_intf, vrrp_id, action='Enable'):
        self.step.genStep(f"{action} Tracker on VRRP instance {vrrp_id} on interface {vrrp_intf} on {sp.hostname} through CLI")
        if action == 'Enable':
            cmd = f"interface {vrrp_intf} vrrp {vrrp_id} tracker"
            self.step.genInfo(f"Applying command: {cmd} on {sp.hostname}")
            sp.execute(cmd)
        elif action == 'Disable':
            cmd = f"no interface {vrrp_intf} vrrp {vrrp_id} tracker"
            self.step.genInfo(f"Applying command: {cmd} on {sp.hostname}")
            sp.execute(cmd)
        # self.spsessions[0].execute("interface lan0 vrrp 10 tracker ")
        # self.spsessions[0].execute("interface lan0 vrrp 10 tracker ")

    def tg_datapath_route_config_vrrp_convergence(self, config=True,ipv6=False):
        for tg in self.tgs:
            if tg['name'].endswith('TGA'):
                ip1 = self.tb_params['VRRP_AB-IP']
                subnet1 = ".".join(self.tb_params['TGC2-ETH1'].split(".")[:3])
                if config:
                    cmd_list = [f"ip route add 0.0.0.0/0 via {ip1}",
                                f"ip route add {subnet1}.0/24 via {ip1} dev eth1"]
                    if ipv6:
                        ip1 = self.tb_params['VRRP_AB-V6']
                        subnet1 = ":".join(self.tb_params['TGC2-ETH1-V6'].split(":")[:3])
                        cmd_list = [f"ip -6 route add ::/0 via {ip1}",
                                    f"ip -6 route add {subnet1}::/64 via {ip1} dev eth1"]
                else:
                    cmd_list = [f"ip route del 0.0.0.0/0 via {ip1}",
                                f"ip route del {subnet1}.0/24 via {ip1} dev eth1"]
                    if ipv6:
                        ip1 = self.tb_params['VRRP_AB-V6']
                        subnet1 = ":".join(self.tb_params['TGC2-ETH1-V6'].split(":")[:3])
                        cmd_list = [f"ip -6 route del ::/0 via {ip1}",
                                    f"ip -6 route del {subnet1}::/64 via {ip1} dev eth1"]
                for cmd in cmd_list:
                    result = tg['tgsess'].execute(cmd)
                    self.step.genInfo(f"{cmd} : {result}")

            elif tg['name'].endswith('TGC2'):
                ip2 = self.tb_params['ECVC-LAN2']
                subnet2 = ".".join(self.tb_params['TGA-ETH1'].split(".")[:3])
                if config:
                    cmd_list = [f"ip route add 0.0.0.0/0 via {ip2}",
                                f"ip route add {subnet2}.0/24 via {ip2} dev eth1"]
                    if ipv6:
                        ip2 = self.tb_params['ECVC-LAN2-V6']
                        subnet2 = ":".join(self.tb_params['TGA-ETH1-V6'].split(":")[:3])
                        cmd_list = [f"ip -6 route add ::/0 via {ip2}",
                                    f"ip -6 route add {subnet2}::/64 via {ip2} dev eth1"]
                else:
                    cmd_list = [f"ip route del 0.0.0.0/0 via {ip2}",
                                f"ip route del {subnet2}.0/24 via {ip2} dev eth1"]
                    if ipv6:
                        ip2 = self.tb_params['ECVC-LAN2-V6']
                        subnet2 = ":".join(self.tb_params['TGA-ETH1-V6'].split(":")[:3])
                        cmd_list = [f"ip -6 route del ::/0 via {ip2}",
                                    f"ip -6 route del {subnet2}::/64 via {ip2} dev eth1"]
                for cmd in cmd_list:
                    result = tg['tgsess'].execute(cmd)
                    self.step.genInfo(f"{cmd} : {result}")





    def configIPSLA(self,json_data,nepk):
        ret = postGmsRestSession(GmsRestURL.GMS_IPSLA_MANAGER % nepk, {})
        self.step.genStep("Remove all IPSLA by GMS Response: %s" % ret)

        ret = postGmsRestSession(GmsRestURL.GMS_IPSLA_MANAGER % nepk, json_data)
        self.step.genStep("Create IPSLA by GMS Response: %s" % ret)


    def checkIPSLAStateUp(self, loop=30,sess=None):
        for i in range(loop):
            self.step.genStep('Loop [%s]----Verify Oper Status to be Up' % i)
            status = self.getIPTrackingStatus(sess)
            if status['Oper Status'] == 'Up':
                self.step.genStep("Oper Status Up ")
                return
            else:
                time.sleep(5)
        assert_true(False, "Status is not Up over 30 times.")

    def getIPTrackingStatus(self,sess=None):
        if sess is None:
            sess = self.spsessions[1]
        else:
            sess = sess

        response = sess.execute("show ip-tracking manager")
        lines = response.splitlines()
        status = {}
        for line in lines:
            if ":" in line:
                fields_array = line.split(':')
                status[fields_array[0].strip()] = ''.join(fields_array[1:]).strip()
        return status

    def getRemoteApplianceVRRPLogs(self):
        '''
            admin@SQA-AUTO1-ecvc:~# grep peer_sys /var/log/messages | tail -n 6
            2025-09-24T23:08:54.102482-07:00 SQA-AUTO1-ecvc tunneld 26482 - - CPU 2 TID 1140335833408960: [tunneld.NOTICE]: cpkt_update_peer_system_state() cpkt_update_peer_system_state: tid 108, site 1, sysid 641234, state 50
            2025-09-24T23:08:54.105015-07:00 SQA-AUTO1-ecvc tunneld 26482 - - CPU 2 TID 1140335833408960: [tunneld.NOTICE]: cpkt_update_peer_system_state() cpkt_update_peer_system_state: tid 107, site 1, sysid 641235, state 60
            2025-09-24T23:08:54.266141-07:00 SQA-AUTO1-ecvc tunneld 26482 - - CPU 2 TID 1140335833408960: [tunneld.NOTICE]: cpkt_update_peer_system_state() cpkt_update_peer_system_state: tid 103, site 1, sysid 641234, state 50
            2025-09-24T23:08:54.685235-07:00 SQA-AUTO1-ecvc tunneld 26482 - - CPU 2 TID 1140335833408960: [tunneld.NOTICE]: cpkt_update_peer_system_state() cpkt_update_peer_system_state: tid 105, site 1, sysid 641235, state 60
            2025-09-24T23:08:55.271265-07:00 SQA-AUTO1-ecvc tunneld 26482 - - CPU 2 TID 1140335833408960: [tunneld.NOTICE]: cpkt_update_peer_system_state() cpkt_update_peer_system_state: tid 101, site 1, sysid 641234, state 50
            2025-09-24T23:08:55.692612-07:00 SQA-AUTO1-ecvc tunneld 26482 - - CPU 2 TID 1140335833408960: [tunneld.NOTICE]: cpkt_update_peer_system_state() cpkt_update_peer_system_state: tid 104, site 1, sysid 641235, state 60
            admin@SQA-AUTO1-ecvc:~#
        '''
        self.step.genStep("Get the VRRP related logs from remote appliance")
        # self.spsessions[2].execute('logging local notice')
        # self.spsessions[2].execute('logg feature convergence notice')
        applianceCliToShell(self.spsessions[2])
        # output = self.spsessions[2].execute('grep peer_sys /var/log/messages | tail -n 10')
        output = self.spsessions[2].execute('grep peer_sys /var/log/messages | grep tid | tail -n 10 ')
        applianceShellToCli(self.spsessions[2])
        self.step.genInfo("VRRP related logs from remote appliance : %s" % output)
        return output


    def getHAShowSystemSiteListDump(self):
        site_dump = {}
        for sp in range(len(self.sps[:2])):
            site_dump[self.sps[sp]['name']] = {}
            self.step.genStep("Get the output of 'show system site-list dump' on appliance %s" % self.sps[sp]['name'])
            output = self.spsessions[sp].execute('show system site-list dump')
            for line in output.splitlines():
                dlist = line.split(":")
                if 'DEVICE' in line:
                    site_dump[self.sps[sp]['name']][dlist[0]] = dlist[1].strip()
                elif 'instance ifname' in line:
                    site_dump[self.sps[sp]['name']][dlist[0]] = dlist[1].strip()
                elif 'instance vrrp group' in line:
                    site_dump[self.sps[sp]['name']][dlist[0]] = dlist[1].strip()
            self.step.genStep("Get the output of 'show system' on appliance %s" % self.sps[sp]['name'])
            output2 = self.spsessions[sp].execute('show system')
            for line in output2.splitlines():
                if 'System ID' in line:
                    site_dump[self.sps[sp]['name']][line.split(":")[0].strip()] = line.split(":")[1].strip()

        self.step.genInfo("site dump details are : %s" % site_dump)
        return site_dump

    def getRemoteShowSystemSiteListDump(self):
        site_dump = {}
        site_dump[self.sps[2]['name']] = {}
        self.step.genStep("Get the output of 'show system site-list dump' on appliance %s" % self.sps[2]['name'])
        output = self.spsessions[2].execute('show system site-list dump')
        for line in output.splitlines():
            dlist = line.split(":")
            if 'DEVICE' in line:
                site_dump[self.sps[2]['name']][dlist[0]] = dlist[1].strip()
        self.step.genStep("Get the output of 'show system' on appliance %s" % self.sps[2]['name'])
        output2 = self.spsessions[2].execute('show system site-list')
        match = re.search(r"master peerid:(\d+).*backup peerid:(\d+)", output2)
        if match:
            master_peerid = match.group(1)
            backup_peerid = match.group(2)
            site_dump[self.sps[2]['name']]['master'] = {'peerid': master_peerid}
            site_dump[self.sps[2]['name']]['backup'] = {'peerid': backup_peerid}
        self.step.genInfo("site dump details are : %s" % site_dump)
        return site_dump

    def getRemoteShowSubnetDump(self):
        self.step.genStep("Get the output of 'show subnet dump' on appliance %s" % self.sps[2]['name'])
        result = {}
        output = self.spsessions[2].execute('show subnet dump')
        for line in output.splitlines():
            if "device status:" in line:
                # Extract subnet, appliance name and status
                subnet = line.split()[0]
                # '''appliance_match = re.search(r'\d+\.\d+\.\d+\.\d+\(([^)]+)\)', line)'''
                # appliance_match = re.search(r'((?:\d{1,3}\.){3}\d{1,3}/\d+|[a-fA-F0-9:]+::(?:/\d+)?)[^\s]*\(([^)]+)\)',
                #                             line)
                appliance_match = re.search(r'\(([^)]+)\)',line)


                status_match = re.search(r'device status: (\w+)', line)

                if appliance_match and status_match:
                    appliance = appliance_match.group(1)
                    status = status_match.group(1)

                    # Initialize nested structure if needed
                    if appliance not in result:
                        result[appliance] = {}
                    if status not in result[appliance]:
                        result[appliance][status] = []

                    # Add subnet to appropriate list
                    result[appliance][status].append(subnet)
        self.step.genInfo("\n subnet dump details are : %s \n" % result)
        return result

    def send_iperf_traffic_vrrp_convergence(self, tga_sess=None, tgc2_sess=None, server_port=5201, duration=60, output_file="iperf_vrrp_convergence.txt", server_ip=None):
        """
        Start iperf3 server on TGA and iperf3 client on TGC2, write output to a file, and save it.
        Args:
            tga_sess: Session object for TGA (server)
            tgc2_sess: Session object for TGC2 (client)
            server_port: Port for iperf3 server (default 5201)
            duration: Duration of iperf3 test in seconds (default 60)
            output_file: File to write iperf3 output (default 'iperf_vrrp_convergence.txt')
            server_ip: IP address of TGA (server) to connect from TGC2
        """
        self.step.genStep(f"Start iperf3 server on TGA and client on TGC2, output to {output_file}")
        if tga_sess is None or tgc2_sess is None or server_ip is None:
            raise ValueError("tga_sess, tgc2_sess, and server_ip must be provided")

        # Clear the output file on both TGA and TGC2 before starting
        tga_sess.execute(f"> {output_file}")
        tgc2_sess.execute(f"> {output_file}")

        # Start iperf3 server on TGA
        server_cmd = f"nohup iperf3 -s -p {server_port} > {output_file} 2>&1 &"
        server_result = tga_sess.execute(server_cmd)
        self.step.genInfo(f"Started iperf3 server on TGA: {server_cmd}\nResult: {server_result}")

        time.sleep(2)  # Give server time to start

        # Start iperf3 client on TGC2
        client_cmd = f"nohup iperf3 -c {server_ip} -u -p {server_port} -b 1M -l 125 -t {duration} > {output_file} 2>&1 &"
        client_result = tgc2_sess.execute(client_cmd)
        self.step.genInfo(f"Started iperf3 client on TGC2: {client_cmd}\nResult: {client_result}")


    def getIperfTrafficOutput(self, tga_sess, tgc2_sess, output_file="iperf_vrrp_convergence.txt"):
        """
        Retrieve and parse iperf3 output from both server and client, extracting lost packets and loss percentage.
        Args:
            tga_sess: Session object for TGA (server)
            tgc2_sess: Session object for TGC2 (client)
            output_file: File where iperf3 output is stored (default 'iperf_vrrp_convergence.txt')
        Returns:
            dict: Parsed results with loss info from both server and client
        """
        self.step.genStep(f"Retrieve and parse iperf3 output from {output_file} on both TGA and TGC2")
        tga_sess.execute("killall -9 iperf3")
        tgc2_sess.execute("killall -9 iperf3")
        time.sleep(5)  # Wait for processes to terminate and output to be written


        server_output = tga_sess.execute(f"cat {output_file}")
        client_output = tgc2_sess.execute(f"cat {output_file}")

        self.step.genInfo(f"iperf3 server output:\n{server_output}")
        self.step.genInfo(f"iperf3 client output:\n{client_output}")

        server_loss = self.parse_iperf_loss(server_output)
        client_loss = self.parse_iperf_loss(client_output)

        self.step.genInfo(f"iperf3 server loss: {server_loss}")
        self.step.genInfo(f"iperf3 client loss: {client_loss}")
        return {"server": server_loss, "client": client_loss, "server_output": server_output, "client_output": client_output}

    def parse_iperf_loss(self, output):
        # Only match the last summary line with loss info, e.g.:
        # [  5]   0.00-60.00  sec  7.15 MBytes  1000 Kbits/sec  1.023 ms  12/59999 (0.02%)  receiver
        loss_pattern = re.compile(r"(\d+)/(\d+)[^\d]+\((\d+\.?\d*)%\).*")
        last_match = None
        for line in output.splitlines():
            match = loss_pattern.search(line)
            if match:
                last_match = (match, line)
        if last_match:
            match, line = last_match
            lost = int(match.group(1))
            total = int(match.group(2))
            loss_pct = float(match.group(3))
            return {"lost": lost, "total": total, "loss_pct": loss_pct, "line": line}
        return None
