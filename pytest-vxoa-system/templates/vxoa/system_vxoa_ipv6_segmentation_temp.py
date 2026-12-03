from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
from templates.vxoa.system_vxoa_dhcpv6_temp import SystemVxoaDHCPv6Temp
from urllib.error import HTTPError
import copy
import re
import time

class SystemVxoaIPv6SegmentationTemp(SystemVxoaDHCPv6Temp,SystemVxoaVRFTemp):
    """
    This is a generic VRF template to configure common vrf methods used by all testcases
    1. Enable vrf
    2. Add segments
    3. Disable Vrf.
    4. Delete segments
    5. Get segments
    8. Enable end to end ZBF (required for vrf builds)
    9. Update deployment profile with vrf
    11. Add loopback with vrf


    author: srath
    """
    def init(self):
        self.vrf_init()
        self.dep_vrfs =  ['Admin','User','Default']
        self.vrfs = ['Admin', 'User','Default']
        self.dep_zones = self.drive_data['dep_zones']
        #self.dep_zones = ["Default", "Default"]
        self.ipv4_intf_address = self.drive_data['ipv4_intf_address']
        self.ipv6_intf_address = self.drive_data['ipv6_intf_address']
        self.ipv4_intf_address_1 = self.drive_data['ipv4_intf_address_1']
        # self.base_vrfs = ["Default", "Default"]
        # self.base_zones = ["Default", "Default"]
        self.fwmode_ids = {"AllowAll": 0,
                      "Harden": 1,
                      "Stateful": 2,
                      "StatefulSNAT": 3}
        self.tgs = self.drive_data['tgs']
        self.tgs_info = createSpecificTgInfos(self.tgs, 'full')
        self.tga = self.tgs_info[0]
        self.flow_ips = [self.tb_params["TGA1-ETH1"], self.tb_params["TGB1-ETH1"]]
        self.ports = [5000,4000]
        self.zones=['Red','Green','Default']
        self.vrf = ['ADMIN', 'CLIENT', 'Default']
        self.mask_ipv6 = 64
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.mgr_port_monitor = None
        self.opr_port_monitor = None
        self.mgr_ip_monitor = None
        self.opr_ip_monitor = None
        self.mgr_vrrp_monitor = None
        self.opr_vrrp_monitor = None
        self.up_action = None
        self.dn_action = None
        self.attributes_type = None
        self.vrs  = []
        self.segments =  []
        self.admin_id = self.get_segment_id(segment=self.vrf[0])
        self.client_id = self.get_segment_id(segment=self.vrf[1])
        self.label = "INET1"
        self.label1 = "INET2"
        self.label2 = "INET3"
        self.label3 = "INET4"
        self.interface_label = {"wan1": self.label, "wan1:1": self.label1, "wan2": self.label2, "wan2:1": self.label3}
        self.labels_on_gms = ["MPLS1", "INET1", "MPLS2", "INET2", "Data", "Voice", "INET3", "INET4"]
        label_ids = self.get_label_ids(labels=self.labels_on_gms)
        self.label_dict = dict(zip(self.labels_on_gms, label_ids))
    def config_alais_intf_on_tg_wanem(self, sess, alias_ip, alias_intf_id, action="add", ipv4=True,intf="eth1"):

        self.step.genStep("Add/Del alias interfaces in TG's")
        if ipv4 == True:
            alias_ip = alias_ip + "/24"
            if action == "add":
                cmd = "ifconfig %s:%s %s up" % (intf,alias_intf_id, alias_ip)
                sess.execute(cmd)
            else:
                if action == "del":
                    cmd = "ifconfig %s:%s %s down" % (intf,alias_intf_id, alias_ip)
                    sess.execute(cmd)
        else:
            alias_ip = alias_ip + "/64"
            if action == "add":
                cmd ="ip addr add %s dev %s:%s" % (alias_ip, intf, alias_intf_id)
                sess.execute(cmd)
            else:
                if action == "del":
                    cmd ="ip addr del %s dev %s:%s" % (alias_ip, intf, alias_intf_id)
                    sess.execute(cmd)
            #ip addr add <ip_address>/mask dev eth1:1
    def config_sub_int_on_tg_or_wanem(self,sess,sub_ip,sub_intf_id,action="add",vlan=0,ipv4=True,intf="eth1"):

        self.step.genStep("Add/Del vlan interfaces in TG's")
        if ipv4 == True:
            if action == "add":
                cmd = "ip link add link %s name %s type vlan id %s" % (intf,sub_intf_id, str(vlan))
                cmd1 = "ifconfig %s %s netmask 255.255.255.0" % (sub_intf_id, sub_ip)
            elif action == "del":
                cmd = "ip link del link %s name %s type vlan id %s" % (intf,sub_intf_id, str(vlan))
                cmd1 = " ifconfig %s %s netmask 255.255.255.0" % (sub_intf_id, sub_ip)
        else:
            if action == "add":
                cmd = "ip link add link %s name %s type vlan id %s" % (intf,sub_intf_id, str(vlan))
                cmd1 = "ifconfig %s inet6 add %s/64" % (sub_intf_id, sub_ip)
                cmd2 = "ifconfig %s up" % sub_intf_id
            elif action == "del":
                cmd = "ip link del link %s name %s type vlan id %s" % (intf,sub_intf_id, str(vlan))
                cmd1 = "ifconfig %s inet6 del %s" % (sub_intf_id, sub_ip)
        self.step.genStep(cmd)
        sess.execute(cmd)
        self.step.genStep(cmd1)
        sess.execute(cmd1)
        if action == "add" and ipv4 == False:
            self.step.genStep(cmd2)
            sess.execute(cmd2)

    def restore_deployment(self,sp=None,deployment=None):
        if sp is None:
            sp = self.sps[0]
        if deployment is None:
            deployment = self.deep_app1_deployment


        appliancePostBySp(RestURL.DEPLOYMENT, deployment, sp)



    def config_static_ip_on_wan_intf(self, sps, ip, mask, ip_next_hop, app1_deployment, if_name):
        for i, dep_ifaces in enumerate(
                app1_deployment["modeIfs"]):  # dep_data["modeIfs"] is a list of dict, lan0/lan1/wan0
            if if_name == dep_ifaces["ifName"]:
                # dep_ifaces["applianceIPs"].append(dep_ifaces["applianceIPs"][0].copy())
                dep_ifaces["applianceIPs"][0]['ip'] = ip
                dep_ifaces["applianceIPs"][0]['wanNexthop'] = ip_next_hop
                dep_ifaces["applianceIPs"][0]['mask'] = mask
                new_dep = []
                new_dep.append(dep_ifaces["applianceIPs"][0])
                app1_deployment["modeIfs"][i]['applianceIPs'] = new_dep
                break

        logging.info("Deployment data to post %s" % app1_deployment)
        appliancePostBySp(RestURL.DEPLOYMENT, app1_deployment, sps)

    def verify_fw_mode_on_interface(self, sps, interface, fw_mode,intf_id=0):
        """
        Verify the firewall mode on the interface
        :param sps: sps
        :param interface: interface
        :param fw_mode: firewall mode
        :return: None
        """
        deployment = applianceGetBySp(RestURL.DEPLOYMENT, sps)
        for i, dep_ifaces in enumerate(deployment["modeIfs"]):
            if interface == dep_ifaces["ifName"]:
                assert_true(self.fwmode_ids[fw_mode] == dep_ifaces["applianceIPs"][intf_id]["harden"],
                    "Excepted Firewall mode not set on interface %s" % interface)

    def configure_port_forwarding(self, nepk, port_configuration):

        postGmsRestSession(GmsRestURL.GMS_PORTFORWARDING2 % nepk, port_configuration)

    def check_ipsla_created(self,expected=True,sp=None, intf=None, label =None,expected_status="Up", loop=5, interval=30):
        if sp is None:
            sp = self.sps[0]
        self.step.genStep("Verifying IPSLA status on %s" % sp['name'])
        iter = 1
        loop_flag = True
        time.sleep(interval)
        ipsla_status = {}
        while iter < loop and loop_flag is True:
            ipsla_data = applianceGetBySp(RestURL.IPSLA_STATE_MANAGERS, sp)
            self.step.genInfo(str(ipsla_data))

            if not ipsla_data:
                if expected:
                    iter += 1
                    time.sleep(interval)
                    self.step.genInfo("Looping--%s.. No IPSLA rules seen yet" % iter)
                    continue
                else:
                    self.step.genInfo("no ipsla rules seen in %s" % sp['name'])
                    break
            else:
                for mgr, ipsla_detail in list(ipsla_data.items()):
                    oper_type_str = ipsla_detail['oper_type_str']
                    assert_true("Port %s tunnel N/A label %s" % (intf,label) in oper_type_str, "IPSLA rule is not created for intf")
                    iter += 1
                    break
                break

        self.step.genInfo("IPSLA status for Hpe sse tunnels verified in %s. All are in %s state" % (sp['name'], expected_status))

    def check_ipsla_state(self, sp=None, dest_tunnel=None, expected_status="Up", loop=10, interval=30):

        if sp is None:
            sp = self.sps[0]
        self.step.genStep("Verifying IPSLA status on %s" % sp['name'])
        iter = 1
        loop_flag = True
        time.sleep(interval)
        ipsla_status = {}
        while iter < loop and loop_flag is True:
            ipsla_data = applianceGetBySp(RestURL.IPSLA_STATE_MANAGERS, sp)
            self.step.genInfo(str(ipsla_data))
            if not ipsla_data:
                iter += 1
                time.sleep(interval)
                self.step.genInfo("Looping--%s.. No IPSLA rules seen yet" % iter)
                continue
            for mgr, ipsla_detail in list(ipsla_data.items()):
                if ipsla_detail['curr_status_detail'] == 'Pending 1st Poll':
                    time.sleep(interval)
                    ipsla_data = applianceGetBySp(RestURL.IPSLA_STATE_MANAGERS, sp)
                    continue
            time.sleep(30)
            for mgr, ipsla_detail in list(ipsla_data.items()):
                tunnel_name = ipsla_detail['up_action_type'].split()[3]
                if dest_tunnel is None:
                    ipsla_status[tunnel_name] = ipsla_detail['curr_status']
                else:
                    if dest_tunnel in ipsla_detail['up_action_type']:
                        ipsla_status[tunnel_name] = ipsla_detail['curr_status']
                        break
            loop_flag = False
            for tunnel, status in list(ipsla_status.items()):
                if expected_status != status:
                    self.step.genInfo("Looping..Waiting for all IPSLA to be in %s state" % expected_status)
                    loop_flag = True
                    iter += 1
                    time.sleep(interval)
                    break
        assert len(ipsla_data) > 0, "No IPSLA rules found in %s" % sp['name']
        for tunnel, status in list(ipsla_status.items()):
            assert status == expected_status, "IPSLA for tunnel %s status is not in %s state in %s" % (tunnel, expected_status, sp['name'])
        self.step.genInfo("IPSLA status of tunnels verified in %s. All are in %s state" % (sp['name'], expected_status))


        # sess.execute('ip-tracking operation %s attributes type=%s;port-label=%s' % (self.opr_vrrp_monitor, self.monitor_type, self.monitor_label_port))
        # time.sleep(2)

    def getIPTrackingStatus(self):
        sess = self.spsessions[0]

        response = sess.execute("show ip-tracking manager")
        lines = response.splitlines()
        status = {}
        for line in lines:
            if ":" in line:
                fields_array = line.split(':')
                status[fields_array[0].strip()] = ''.join(fields_array[1:]).strip()

        return status

    def checkIPSLAStateUp(self, loop=30):
        for i in range(loop):
            self.step.genStep('Loop [%s]----Verify Oper Status to be Up' % i)
            status = self.getIPTrackingStatus()
            if status['Oper Status'] == 'Up':
                self.step.genStep("Oper Status Up ")
                return
            else:
                time.sleep(5)
        assert_true(False, "Status is not Up over 30 times.")
    def checkIPSLAStateDown(self, loop=30):
        for i in range(loop):
            self.step.genStep('Loop [%s]----Verify Oper Status to be Down' % i)
            status = self.getIPTrackingStatus()
            if status['Oper Status'] == 'Down':
                self.step.genStep("Oper Status Down")
                return
            else:
                time.sleep(5)
        assert_true(False, "Status is not Down over 30 times.")
    def deleteIPSLARule(self):
        sess = self.spsessions[0]
        if self.mgr_port_monitor:
            mgr_monitor = self.mgr_port_monitor
            opr_monitor = self.opr_port_monitor
        elif self.mgr_ip_monitor:
            mgr_monitor = self.mgr_ip_monitor
            opr_monitor = self.opr_ip_monitor
        else:
            mgr_monitor = self.mgr_vrrp_monitor
            opr_monitor = self.opr_vrrp_monitor

        self.step.genStep('Delete IP SLA on appliance')
        sess.execute('no ip-tracking action %s' % self.dn_action)
        if self.attributes_type == 'tun-up':
            sess.execute('no ip-tracking action %s' % self.up_action)
        if self.up_action == 'UP_ACTION_tun-up_6':
            sess.execute('no ip-tracking action %s' % self.up_action)
        sess.execute('no ip-tracking manager %s' % mgr_monitor)
        sess.execute('no ip-tracking operation %s' % opr_monitor)
        time.sleep(10)

    def verifyAlarms(self, sp=None):
        self.step.genStep("Verify IPsla alarms are generated")
        alarms = self.spsessions[0].execute("show alarms outstanding")

        msg = "An IP SLA monitor is in the Down state"
        if msg in alarms:
            return True
        return False

    def config_dhcp_ip_on_wan_intf(self, sp, wan_intf='wan0', vlan=None, version=6, label=None, fw_mode='Stateful+SNAT', bw=4000):
        self.sp_org_deployment = applianceGetBySp(RestURL.DEPLOYMENT, sp)
        self.sp_deployment = copy.deepcopy(self.sp_org_deployment)

        wan_intf_exists = False
        vlan_exists = False
        intf_mode = "dhcpv6" if version == 6 else "dhcpv4"

        if vlan:
            for modeIf in self.sp_deployment["modeIfs"]:
                if modeIf["ifName"] == wan_intf:
                    wan_intf_exists = True
                    for appIp in modeIf["applianceIPs"]:
                        if vlan == appIp.get('vlan'):
                            self.step.genStep("Configuring vlan %s on %s interface with the %s ip." % (vlan, wan_intf, intf_mode))
                            vlan_exists = True
                            appIp['ip'] = ""
                            appIp.pop('mask', None)
                            appIp['wanNexthop'] = ""
                            appIp['dhcp'] = True
                            appIp['version'] = version
                            appIp['intf_mode'] = intf_mode
                            appIp['maxBW']['outbound'] = bw
                            appIp['label'] = "" if not label else str(
                                self.get_label_id(sp, "wan", label_name=label))
                            appIp["harden"] = self.get_fwmode_id(fw_mode)
                            break
                    break
            assert wan_intf_exists, "Wan interface %s is not existed to config vlan with id %s." % (wan_intf, vlan)
            if not vlan_exists:
                sub_intf = {'ip': "",
                            'wanNexthop': "",
                            'dhcp': True,
                            'version': version,
                            'intf_mode': intf_mode,
                            'label': "" if not label else str(self.get_label_id(sp, "wan", label_name=label)),
                            'harden': self.get_fwmode_id(fw_mode)}
                sub_intf['maxBW']['outbound'] = bw
                self.step.genStep("Configuring vlan %s on %s interface with the %s ip." % (vlan, wan_intf, intf_mode))
                modeIf["applianceIPs"].append(sub_intf)

        else:
            for modeIf in self.sp_deployment["modeIfs"]:
                if modeIf["ifName"] == wan_intf:
                    self.step.genStep("Configuring '%s' interface with the %s ip." % (wan_intf, intf_mode))
                    modeIf["applianceIPs"][0]['ip'] = ""
                    modeIf["applianceIPs"][0].pop('mask', None)
                    modeIf["applianceIPs"][0]['wanNexthop'] = ""
                    modeIf["applianceIPs"][0]['dhcp'] = True
                    modeIf["applianceIPs"][0]['version'] = version
                    modeIf["applianceIPs"][0]['intf_mode'] = intf_mode
                    modeIf["applianceIPs"][0]['maxBW']['outbound'] = bw
                    modeIf["applianceIPs"][0]['label'] = "" if not label else str(self.get_label_id(sp, "wan", label_name=label))
                    modeIf["applianceIPs"][0]["harden"] = self.get_fwmode_id(fw_mode)
                    if len(modeIf["applianceIPs"]) > 1:
                        modeIf["applianceIPs"].pop(1)

                    break

        self.step.genInfo("Deployment data is: %s" % self.sp_deployment)
        appliancePostBySp(RestURL.DEPLOYMENT, self.sp_deployment, sp)
    def get_label_id(self, sp, interface_type=None, label_name=None):
        '''
        This method is used to get the label id from label name and interface type
        :param sp:
        :param interface_type: interface type eg. lan/wan
        :param label_name: label name eg. "Data"/"MPLS1"
        '''
        label = None
        assert interface_type is not None, "interface type can't be None"
        tail_url = RestURL.INTERFACES_LABELS + "/" + interface_type
        lan_labels = applianceGetBySp(tail_url, sp)
        for lab_id, lab_name in list(lan_labels.items()):
            if lab_name == label_name:
                label_id = lab_id
                break
        return label_id
    def get_fwmode_id(self, fw_mode):
        fwmode_ids = {"Allow All": 0,
                      "Harden": 1,
                      "Stateful": 2,
                      "Stateful+SNAT": 3}
        assert fw_mode in fwmode_ids, "Fwmode %s is not a valid mode, please use any fwmode from the list %s." % (fw_mode, list(fwmode_ids.keys()))
        return fwmode_ids[fw_mode]

    def configVRRPByRest(self, exp_cfg={}):
        for sp, name in enumerate(self.sp_names):
            vrrp_data = []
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
                    "groupId": exp_vrrp['group_id'],
                    "version": exp_vrrp['version'],
                    "mode": "",
                    "master_transitions": "",
                    "masterip": "::",
                    "uptime": "",
                    "vipowner": False, "vmac": ""
                }
                vrrp_data.append(vrrp_tmp)
            self.step.genStep("Config VRRP on appliance %s By Rest" % name)
            self.step.genInfo("vrrp_data: %s" % vrrp_data)
            # if self.vrrp_rest_type == 'gms':
            #     add_vrrp = postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_VRRP % self.sp_nepk[sp], vrrp_data)
            # else:
            add_vrrp = appliancePostBySp(RestURL.VRRP, vrrp_data, self.sps[sp])
            self.step.genInfo(add_vrrp)

    def deleteVRRPByRest(self, exp_cfg={}):
        for sp, name in enumerate(self.sp_names):
            vrrp_data = []
            self.step.genStep("Config VRRP on appliance %s By Rest" % name)
            self.step.genInfo("vrrp_data: %s" % vrrp_data)
            # if self.vrrp_rest_type == 'gms':
            #     add_vrrp = postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_VRRP % self.sp_nepk[sp], vrrp_data)
            # else:
            add_vrrp = appliancePostBySp(RestURL.VRRP, vrrp_data, self.sps[sp])
            self.step.genInfo(add_vrrp)

    def add_label(self, lan_label=None, wan_label=None):
        self.step.genInfo("Configure label on GMS")
        self.step.genInfo("update lan labels: {}".format(lan_label))
        self.step.genInfo("update wan labels: {}".format(wan_label))
        data = getGmsRestSession(GmsRestURL.GMS_INTERFACELABELS)
        if lan_label:
            data["lan"].update(lan_label)
            self.step.genInfo(data)
            postGmsRestSession(GmsRestURL.GMS_INTERFACELABELS, data)
        elif wan_label:
            wan_label_ids = [id for id in data['wan']]
            wan_label_list = [data['wan'][i]["name"] for i in wan_label_ids]
            new_wan_labe_id = [i for i in wan_label]
            if wan_label[new_wan_labe_id[0]]["name"] not in wan_label_list:
                data["wan"].update(wan_label)
                self.step.genInfo("Wan label {} added".format(wan_label[new_wan_labe_id[0]]["name"]))
                self.step.genInfo(data)
                postGmsRestSession(GmsRestURL.GMS_INTERFACELABELS, data)
            else:
                self.step.genInfo(data)
                self.step.genInfo("{} Label already present".format(wan_label[new_wan_labe_id[0]]["name"]))
    def get_segment_id(self, segment='Default'):
        segments = self.get_segments(detail=True)
        for seg in segments:
            if seg['name'] == segment:
                return seg['id']

    def get_iface_ids(self, spsession,ip="ipv4"):
        """
        :param ids:(str) ids of interfaces
            Eg: "2 4 6"
        :param tunbug_res:(str) tunbug not1 command result
        :return:(list)interface names



        """
        tunbug_res = spsession.execute("tunbug not1")
        if ip == "ipv4":
            ids = re.findall(r'Primary list\(after brownout.*\): (.*) \r', tunbug_res)[0]
        else:
            ids = re.findall(r'IPv6 Primary list\(after brownout.*\): (.*) \r', tunbug_res)[0]
        for i in range(20):
            # dict([(id,iface1), (id,iface2)])
            if ip == "ipv4":
                ids_ifaces = dict(re.findall("(\d+)\s+/(\w+:1)", tunbug_res))
            else:
                ids_ifaces = dict(re.findall("(\d+)\s+/(\w+)", tunbug_res))
            try:
                interfaces = [ids_ifaces[key] for key in ids.split()]
                break
            except KeyError as missed_id:
                self.step.genInfo("id not found so running tunbug agaian, Exception: key error: " + str(missed_id))
                time.sleep(60)
                tunbug_res = spsession.execute("tunbug not1")
        self.step.genInfo("Result of ids and interface: " + str(interfaces))
        return interfaces

    def get_internal_subnets(self, value="ipv6", segment=None,nonDefaultRoutes=False):
        '''
        This method gets the internal subnets in BIO
        '''
        self.step.genStep("Get the internal subnets in BIO config")
        data = getGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2)
        if segment == None:
            self.step.genInfo(data[value])
            return data[value]
        elif nonDefaultRoutes:
            return data["nonDefaultRoutes"]
        else:
            self.step.genInfo(data["segmentIpv6"])
            return data["segmentIpv6"]

    def modify_internal_subnets(self, value="ipv6", subnet_to_add=None, subnet_to_remove=None, segment=None,
                                nonDefaultRoutes=False):
        '''
        This method modifies the internal subnet in BIO
        value: "ipv4"/"ipv6"
        subnet_to_add: subnet to be added in internal subnet under value(ipv4/ipv6) list
        subnet_to_remove: subnet to be removed in internal subnet under value(ipv4/ipv6) list
        '''
        self.step.genStep("Modify the internal subnets in BIO config")
        data = getGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2)
        if subnet_to_add and segment == None:
            self.step.genStep("Adding new subnet in internal subnets")
            if value in list(data.keys()):
                subnets_list = [x for x in data[value]]
                for subnet in subnet_to_add:
                    if subnet not in subnets_list:
                        subnets_list.append(subnet)
                self.step.genInfo(subnets_list)
                data[value] = subnets_list
        if subnet_to_remove and segment == None:
            self.step.genStep("Removing subnet in internal subnets")
            if value in list(data.keys()):
                subnets_list = [x for x in data[value]]
                for subnet in subnet_to_remove:
                    if subnet in subnets_list:
                        subnets_list.remove(subnet)
                self.step.genInfo(subnets_list)
                data[value] = subnets_list
        if segment and subnet_to_add:
            # "segmentIpv6

            subnets_list = [x for x in data["segmentIpv6"]]
            for subnet in subnet_to_add:
                if segment == "Default":
                    self.step.genStep("Adding new subnet in internal subnets with segment default")
                    subnet1 = '0' + ':' + subnet
                else:
                    self.step.genStep("Adding new subnet in internal subnets with segment %s" % segment)
                    subnet1 = str(self.get_segment_id(segment=segment)) + ':' + subnet
                if subnet1 not in subnets_list:
                    subnets_list.append(subnet1)
            self.step.genInfo(subnets_list)
            data["segmentIpv6"] = subnets_list
            data["nonDefaultRoutes"] = False
        if segment and subnet_to_remove:
            subnets_list = [x for x in data["segmentIpv6"]]
            for subnet in subnet_to_remove:
                if segment == "Default":
                    self.step.genStep("removing subnet in internal subnets with segment default")
                    subnet2 = '0' + ':' + subnet
                else:
                    self.step.genStep("removing subnet in internal subnets with segment %s" % segment)
                    subnet2 = str(self.get_segment_id(segment=segment)) + ':' + subnet
                if subnet2 in subnets_list:
                    subnets_list.remove(subnet2)
            self.step.genInfo(subnets_list)
            data["segmentIpv6"] = subnets_list
        if nonDefaultRoutes:
            data["nonDefaultRoutes"] = True
        # del data["segmentedIpv6Enabled"]
        postGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2, data)
        self.step.genInfo("Waiting for internal subnets to get applied to appliances")


    def get_label_ids(self, labels=None):
        '''
        This method is used to get the label ids for label names
        :param labels: list of label names
        :return: list of label ids
        '''
        int_labels = getGmsRestSession(GmsRestURL.GMS_INTERFACELABELS)
        lan_labels = int_labels["lan"]
        wan_labels = int_labels["wan"]
        label_ids = []
        for label in labels:
            for label_id, label_info in list(lan_labels.items()):
                if label == label_info['name']:
                    label_ids.append(label_id)
                    break
            for label_id, label_info in list(wan_labels.items()):
                if label == label_info['name']:
                    label_ids.append(label_id)
                    break
        return label_ids




