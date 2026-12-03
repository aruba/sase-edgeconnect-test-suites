import lab_credentials
from api.common.apmgm_dependency import *
import session
from api.cli.configurationcli import *
from api.cli.configurationcli import *
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
from ipaddress import ip_address, IPv4Address, IPv6Address, IPv6Network, IPv4Network
import re


class SystemVxoaIPv6SlaacTemp(SystemVxoaVRFTemp):
    """
    Template for IPv6 SLAAC feature testcases.
    Author: npadala
    """

    def setUp(self):
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.step = StepGenerator(self.__class__.__doc__)
        self.gmsrest = GmsRest()
        self.sps = ApMgmGlobals.getallAppliance()
        self.allspsessions = self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.nepk1 = self.gmsrest.getAppliancesNepk(self.sps[0]['name'])
        self.ipv6_address = "2001:1111:1111:1111"
        self.dep_interfaces = self.drive_data['dep_interfaces']
        self.dep_labels = self.drive_data['dep_labels']
        self.dep_fwmodes = self.drive_data['dep_fwmodes']
        self.dep_zones = self.drive_data['dep_zones']
        self.all_zones = self.drive_data['all_zones']
        self.all_segments = self.drive_data['all_segments']
        self.all_lan_labels = self.drive_data['all_lan_labels']
        self.all_wan_labels = self.drive_data['all_wan_labels']
        self.intf_modes = self.drive_data['intf_modes']
        self.traffic_src = self.drive_data['traffic_src'][0]
        self.flow_src_ipv6 = self.tb_params['tga-eth1']
        self.flow_src_ipv4 = self.tb_params['tga-eth1-ipv4']
        self.traffic_dst = self.drive_data['traffic_dst'][0]
        self.flow_dst_ipv6 = self.tb_params['tgb-eth1']
        self.flow_dst_ipv4 = self.tb_params['tgb-eth1-ipv4']
        self.flow_count = 1
        self.flow_index = 0
        self.overlay_name = self.drive_data['BIO'][0]
        self.spa_init_org_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.spb_init_org_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.beyond9600 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0444')))
        self.init()

    # Overload the 'init' method to initialize variable
    def init(self):
        pass

    def SystemVxoaIPv6SlaacTemp(self):
        self.config_wan_intf()

    def config_wan_intf(self):
        pass

    def config_static_ip_on_wan_intf(self, sp, ip, nexthop, wan_intf='wan0', vlan=None, version=6, label=None, fw_mode='Allow All', bw=4000):
        self.sp_org_deployment = applianceGetBySp(RestURL.DEPLOYMENT, sp)
        self.sp_deployment = copy.deepcopy(self.sp_org_deployment)

        wan_intf_exists = False
        vlan_exists = False
        intf_mode = "static"
        mask = 64 if version == 6 else 24

        if vlan:
            for modeIf in self.sp_deployment["modeIfs"]:
                if modeIf["ifName"] == wan_intf:
                    wan_intf_exists = True
                    for appIp in modeIf["applianceIPs"]:
                        if vlan == appIp.get('vlan'):
                            self.step.genStep("Configuring vlan %s on %s interface with the static ip %s." % (vlan, wan_intf, ip))
                            vlan_exists = True
                            appIp['ip'] = ip
                            appIp['mask'] = mask
                            appIp['wanNexthop'] = nexthop
                            appIp['dhcp'] = False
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
                sub_intf = {'ip': ip,
                            'mask': mask,
                            'wanNexthop': nexthop,
                            'dhcp': False,
                            'version': version,
                            'intf_mode': intf_mode,
                            'label': "" if not label else str(self.get_label_id(sp, "wan", label_name=label)),
                            'harden': self.get_fwmode_id(fw_mode)}
                sub_intf['maxBW']['outbound'] = bw
                self.step.genStep("Configuring vlan %s on %s interface with the static ip %s." % (vlan, wan_intf, ip))
                modeIf["applianceIPs"].append(sub_intf)

        else:
            for modeIf in self.sp_deployment["modeIfs"]:
                if modeIf["ifName"] == wan_intf:
                    self.step.genStep("Configuring '%s' interface with the static ip %s." % (wan_intf, ip))
                    modeIf["applianceIPs"][0]['ip'] = ip
                    modeIf["applianceIPs"][0]['mask'] = mask
                    modeIf["applianceIPs"][0]['wanNexthop'] = nexthop
                    modeIf["applianceIPs"][0]['dhcp'] = False
                    modeIf["applianceIPs"][0]['version'] = version
                    modeIf["applianceIPs"][0]['intf_mode'] = intf_mode
                    modeIf["applianceIPs"][0]['maxBW']['outbound'] = bw
                    modeIf["applianceIPs"][0]['label'] = "" if not label else str(self.get_label_id(sp, "wan", label_name=label))
                    modeIf["applianceIPs"][0]["harden"] = self.get_fwmode_id(fw_mode)
                    break

        self.step.genInfo("Deployment data is: %s" % self.sp_deployment)
        appliancePostBySp(RestURL.DEPLOYMENT, self.sp_deployment, sp)

    def config_slaac_ip_on_wan_intf(self, sp, wan_intf='wan0', vlan=None, label=None, fw_mode='Allow All', bw=4000):
        self.sp_org_deployment = applianceGetBySp(RestURL.DEPLOYMENT, sp)
        self.sp_deployment = copy.deepcopy(self.sp_org_deployment)

        wan_intf_exists = False
        vlan_exists = False
        intf_mode = "slaac"
        version = 6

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
                    break

        self.step.genInfo("Deployment data is: %s" % self.sp_deployment)
        appliancePostBySp(RestURL.DEPLOYMENT, self.sp_deployment, sp)

    def config_dhcp_ip_on_wan_intf(self, sp, wan_intf='wan0', vlan=None, version=6, label=None, fw_mode='Allow All', bw=4000):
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
                    break

        self.step.genInfo("Deployment data is: %s" % self.sp_deployment)
        appliancePostBySp(RestURL.DEPLOYMENT, self.sp_deployment, sp)

    def config_dhcpv4_and_dhcpv6_ips_on_wan_intf(self, sp, wan_intf='wan0', vlan=None, ipv4_label=None, ipv6_label=None, fw_mode='Allow All', bw=4000):
        self.sp_org_deployment = applianceGetBySp(RestURL.DEPLOYMENT, sp)
        self.sp_deployment = copy.deepcopy(self.sp_org_deployment)

        wan_intf_exists = False
        vlan_exists = False
        intf_mode = "dhcpv4_dhcpv6"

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
                            appIp['version'] = 6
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
                            'version': 6,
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
                    modeIf["applianceIPs"][0]['version'] = 6
                    modeIf["applianceIPs"][0]['intf_mode'] = intf_mode
                    modeIf["applianceIPs"][0]['maxBW']['outbound'] = bw
                    modeIf["applianceIPs"][0]['label'] = "" if not ipv6_label else str(self.get_label_id(sp, "wan", label_name=ipv6_label))
                    modeIf["applianceIPs"][0]["harden"] = self.get_fwmode_id(fw_mode)

                    ipv4_intf = {'ip': "",
                                 'wanNexthop': "",
                                 'dhcp': True,
                                 'version': 4,
                                 'intf_mode': intf_mode,
                                 'label': "" if not ipv4_label else str(self.get_label_id(sp, "wan", label_name=ipv4_label))}
                    modeIf["applianceIPs"].append(ipv4_intf)
                    break

        self.step.genInfo("Deployment data is: %s" % self.sp_deployment)
        appliancePostBySp(RestURL.DEPLOYMENT, self.sp_deployment, sp)

    def config_dhcpv4_and_slaac_ips_on_wan_intf(self, sp, wan_intf='wan0', vlan=None, ipv4_label=None, ipv6_label=None, fw_mode='Allow All', bw=4000):
        self.sp_org_deployment = applianceGetBySp(RestURL.DEPLOYMENT, sp)
        self.sp_deployment = copy.deepcopy(self.sp_org_deployment)

        wan_intf_exists = False
        vlan_exists = False
        intf_mode = "dhcpv4_slaac"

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
                            appIp['version'] = 6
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
                            #'version': version,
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
                    modeIf["applianceIPs"][0]['version'] = 6
                    modeIf["applianceIPs"][0]['intf_mode'] = intf_mode
                    modeIf["applianceIPs"][0]['maxBW']['outbound'] = bw
                    modeIf["applianceIPs"][0]['label'] = "" if not ipv6_label else str(self.get_label_id(sp, "wan", label_name=ipv6_label))
                    modeIf["applianceIPs"][0]["harden"] = self.get_fwmode_id(fw_mode)

                    ipv4_intf = {'ip': "",
                                 'wanNexthop': "",
                                 'dhcp': True,
                                 'version': 4,
                                 'intf_mode': intf_mode,
                                 'label': "" if not ipv4_label else str(
                                     self.get_label_id(sp, "wan", label_name=ipv4_label))}
                    modeIf["applianceIPs"].append(ipv4_intf)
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

    def get_label_name(self, sp, interface_type=None, label_id=None):
        '''
        This method is used to get the label name from label id and interface type
        :param sp:
        :param interface_type: interface type eg. lan/wan
        :param label_name: label name eg. "Data"/"MPLS1"
        '''
        label = None
        assert interface_type is not None, "interface type can't be None"
        tail_url = RestURL.INTERFACES_LABELS + "/" + interface_type
        lan_labels = applianceGetBySp(tail_url, sp)
        for lab_id, lab_name in list(lan_labels.items()):
            if lab_id == label_id:
                label_name = lab_name
                break
        return label_name

    def get_fwmode_id(self, fw_mode):
        fwmode_ids = {"Allow All": 0,
                      "Harden": 1,
                      "Stateful": 2,
                      "Stateful+SNAT": 3}
        assert fw_mode in fwmode_ids, "Fwmode %s is not a valid mode, please use any fwmode from the list %s." % (fw_mode, list(fwmode_ids.keys()))
        return fwmode_ids[fw_mode]

    def get_fwmode_name(self, fw_mode_id):
        fwmode_ids = {0: "Allow All",
                      1: "Harden",
                      2: "Stateful",
                      3: "Stateful+SNAT"}
        assert fw_mode_id in fwmode_ids, "Fwmode id %s is not valid, please use any id from the list %s." % (fw_mode_id, list(fwmode_ids.keys()))
        return fwmode_ids[fw_mode_id]

    def config_dhcp_or_slaac_on_wan_intf(self, sp, wan_intf='wan0', version=6, intf_mode='slaac', label=None, fw_mode='Allow All'):
        self.sp_org_deployment = applianceGetBySp(RestURL.DEPLOYMENT, sp)
        self.sp_deployment = copy.deepcopy(self.sp_org_deployment)

        if intf_mode.lower() == "dhcpv4_dhcpv6" or intf_mode.lower() == 'dhcpv4_slaac':
            for modeIf in self.sp_deployment["modeIfs"]:
                if modeIf["ifName"] == wan_intf:
                    modeIf["applianceIPs"][0]['ip'] = ''
                    modeIf["applianceIPs"][0]['wanNexthop'] = ''
                    modeIf["applianceIPs"][0]["applianceIPs"][0]['dhcp'] = True
                    modeIf["applianceIPs"][0]["applianceIPs"][0]['version'] = 6
                    modeIf["applianceIPs"][0]["applianceIPs"][0]['intf_mode'] = 'slaac' if intf_mode.lower() == 'dhcpv4_slaac' else 'dhcpv6'

        if intf_mode.lower() == 'slaac':
            version = 6

        for modeIf in self.sp_deployment["modeIfs"]:
            if modeIf["ifName"] == wan_intf:
                modeIf["applianceIPs"][0]['ip'] = ''
                modeIf["applianceIPs"][0]['wanNexthop'] = ''
                modeIf["applianceIPs"][0]["applianceIPs"][0]['dhcp'] = True
                modeIf["applianceIPs"][0]["applianceIPs"][0]['version'] = version

    def get_label(self, sp, interface_type='wan', label_name=None):
        '''
        This method is used to get the label id from label name and interface type
        :param sp:
        :param interface_type: interface type eg. lan/wan
        :param label_name: label name eg. "Data"/"MPLS1"
        '''
        label = None
        assert interface_type is not None, "interface type can't be None"
        tail_url = RestURL.INTERFACES_LABELS + "/" + interface_type
        labels = applianceGetBySp(tail_url, sp)
        for lab_id, lab_name in list(labels.items()):
            if lab_name == label_name:
                label_id = lab_id
                break
        return label_id

    def restoreDeployment(self, sp):
        self.step.genStep("Restore %s deployment." % sp['name'])
        cmds = ["no system router rtr1", "no system router rtr2", "no system router rtr3", "no system router rtr4"] + \
               [x for x in sp['init_script'].splitlines() if 'rtr' in x]
        sp_sess = ApplianceSession(sp)
        for cmd in cmds: sp_sess.execute(cmd)
        sp_sess.close()

    def restore_deployment_using_rest(self, sp, deployment_payload):
        self.step.genStep("Restore %s deployment." % sp['name'])
        self.step.genInfo("Deployment data is: %s" % deployment_payload)
        appliancePostBySp(RestURL.DEPLOYMENT,deployment_payload, sp)

    def verify_link_local_address(self, sp_sess, wan_intf="wan0"):
        self.step.genStep("Verifying the link local address on '%s' for the '%s' interface" % (sp_sess.hostname,
                                                                                               wan_intf))
        sh_intf_ret = sp_sess.execute("show interfaces %s" % wan_intf)
        sh_intf_link_local_addr = re.findall(r"IPv6 address:(.*fe80::.*)", sh_intf_ret)[0].strip().split('/')[0]
        sps_ifconf_ret = sp_sess.execute("_spsexec ifconfig %s" % wan_intf)
        if self.beyond9600:
            sps_ifconf_link_local_addr = re.findall(r"inet6 (fe80::.*)  prefixlen 64  scopeid 0x20<link>", sps_ifconf_ret)[0].split('/')[0]
        else:
            sps_ifconf_link_local_addr = re.findall(r"inet6 addr: (fe80::.*) Scope:Link", sps_ifconf_ret)[0].split('/')[0]
        assert_true(sh_intf_link_local_addr, sps_ifconf_link_local_addr)
        self.step.genInfo("Link local address on '%s' for the '%s' interface is: '%s'" % (sp_sess.hostname, wan_intf,
                                                                                          sps_ifconf_link_local_addr))
        self.step.genInfo("Verify the link local address is a valid IPv6 address.")
        assert_true(type(ip_address(sps_ifconf_link_local_addr)) is IPv6Address)
    
    def verify_ipv6_address(self, sp_sess, exp_ipv6=None, ipv6_network=None, ipv6_range='full', wan_intf="wan0"):
        sh_intf_ret = sp_sess.execute("show interfaces %s" % wan_intf)
        ipv6_addresses = [x.strip().split('/')[0] for x in re.findall(r"IPv6 address:(.*)", sh_intf_ret)]
        self.step.genInfo('IPv6 address found on %s in %s are %s.' % (wan_intf, sp_sess.hostname, ipv6_addresses))
        if exp_ipv6 and not ipv6_network:
            self.step.genStep("Verifying the '%s' interface is having the ipv6 address '%s' on %s." %
                              (wan_intf, exp_ipv6, sp_sess.hostname))
            assert_true(exp_ipv6 in ipv6_addresses)
        elif ipv6_network and ipv6_range == 'full':
            self.step.genStep("Verifying the '%s' interface is having the ipv6 address starts with '%s' on %s." %
                              (wan_intf, ipv6_network.split('/')[0].split("::")[0], sp_sess.hostname))
            act_ipv6_addr = [x for x in ipv6_addresses if ipv6_network.split('/')[0].split("::")[0] in x][0]
            self.step.genInfo('IPv6 address found on %s in %s is %s.' % (wan_intf, sp_sess.hostname, act_ipv6_addr))
            address = IPv6Address(act_ipv6_addr)
            network = IPv6Network(ipv6_network)
            assert_true(address in network)
        elif ipv6_network and ipv6_range != 'full':
            self.step.genStep("Verifying the '%s' interface is having the ipv6 address starts with '%s' and ends "
                              "within the range '%s' on %s." % (wan_intf, ipv6_network.split('/')[0].split("::")[0], ipv6_range, sp_sess.hostname))
            act_ipv6_addr = [x for x in ipv6_addresses if ipv6_network.split('/')[0].split("::")[0] in x][0]
            self.step.genInfo('IPv6 address found on %s in %s is %s.' % (wan_intf, sp_sess.hostname, act_ipv6_addr))
            address = IPv6Address(act_ipv6_addr)
            network = IPv6Network(ipv6_network)
            assert_true(address in network)
            assert_true(self.is_ipv6_in_range(act_ipv6_addr, ipv6_range))

    def is_ipv6_in_range(self, ipv6_addr, exp_range='51-69'):
        ipv6_last_group = ipv6_addr.split(':')[-1]
        return self.str_to_hex(exp_range.split('-')[0]) <= self.str_to_hex(ipv6_last_group) <= self.str_to_hex(exp_range.split('-')[-1])

    def str_to_hex(self, hex_str):
        return hex(int('0x' + hex_str, 16))

    def verify_ipv4_address(self, sp_sess, exp_ipv4=None, ipv4_network=None, ipv4_range='full', wan_intf="wan0", is_secondary_addr=False):
        sh_intf_ret = sp_sess.execute("show interfaces %s" % wan_intf)
        if is_secondary_addr:
            ipv4_addresses = [x.strip().split('/')[0] for x in re.findall(r"Secondary address: (.*)\(alias: %s:1\)" % wan_intf, sh_intf_ret)]
        else:
            ipv4_addresses = [x.strip().split('/')[0] for x in re.findall(r"IPv4 address:(.*)", sh_intf_ret)]
        self.step.genInfo('IPv4 address found on %s in %s are %s.' % (wan_intf, sp_sess.hostname, ipv4_addresses))
        if exp_ipv4 and not ipv4_network:
            self.step.genStep("Verifying the '%s' interface is having the ipv4 address '%s' on %s." %
                              (wan_intf, exp_ipv4, sp_sess.hostname))
            assert_true(exp_ipv4 in ipv4_addresses)
        elif ipv4_network and ipv4_range == 'full':
            self.step.genStep("Verifying the '%s' interface is having the ipv4 address starts with '%s' on %s." %
                              (wan_intf, '.'.join(ipv4_network.split('.')[:3]), sp_sess.hostname))
            act_ipv4_addr = [x for x in ipv4_addresses if '.'.join(ipv4_network.split('.')[:3]) in x][0]
            self.step.genInfo('IPv4 address found on %s in %s is %s.' % (wan_intf, sp_sess.hostname, act_ipv4_addr))
            address = IPv4Address(act_ipv4_addr)
            network = IPv4Network(ipv4_network)
            assert_true(address in network)
        elif ipv4_network and ipv4_range != 'full':
            self.step.genStep("Verifying the '%s' interface is having the ipv4 address starts with '%s' and ends "
                              "within the range '%s' on %s." % (wan_intf, '.'.join(ipv4_network.split('.')[:3]), ipv4_range, sp_sess.hostname))
            act_ipv4_addr = [x for x in ipv4_addresses if '.'.join(ipv4_network.split('.')[:3]) in x][0]
            self.step.genInfo('IPv4 address found on %s in %s is %s.' % (wan_intf, sp_sess.hostname, act_ipv4_addr))
            address = IPv4Address(act_ipv4_addr)
            network = IPv4Network(ipv4_network)
            assert_true(address in network)
            assert_true(int(ipv4_range.split('-')[0]) <= int(act_ipv4_addr.split('.')[-1]) <= int(ipv4_range.split('-')[-1]))

    def get_ipv6_address(self, sp_sess, wan_intf="wan0"):
        sh_intf_ret = sp_sess.execute("show interfaces %s" % wan_intf)
        ipv6_addresses = [x.strip().split('/')[0] for x in re.findall(r"IPv6 address:(.*)", sh_intf_ret)]
        ipv6_addresses = [x for x in ipv6_addresses if not x.startswith('fe80:')]
        self.step.genInfo("IPv6 addresses found for the '%s' interface on '%s' is: %s." % (wan_intf, sp_sess.hostname, ipv6_addresses))
        assert_equal(1, len(ipv6_addresses), "Found more than 1 IPv6 addresses for the '%s' interface on '%s'" % (wan_intf, sp_sess.hostname))
        return ipv6_addresses[0]

    def get_ipv4_address(self, sp_sess, wan_intf="wan0", is_secondary_addr=False):
        sh_intf_ret = sp_sess.execute("show interfaces %s" % wan_intf)
        if is_secondary_addr:
            ipv4_addresses = [x.strip().split('/')[0] for x in
                              re.findall(r"Secondary address: (.*)\(alias: %s:1\)" % wan_intf, sh_intf_ret)]
        else:
            ipv4_addresses = [x.strip().split('/')[0] for x in re.findall(r"IPv4 address:(.*)", sh_intf_ret)]
        self.step.genInfo("IPv4 addresses found for the '%s' interface on '%s' is: %s." % (wan_intf, sp_sess.hostname, ipv4_addresses))
        assert_equal(1, len(ipv4_addresses), "Found more than 1 IPv4 addresses for the '%s' interface on '%s'" % (wan_intf, sp_sess.hostname))
        return ipv4_addresses[0]

    def set_config_to_send_traffic_via_underlay_tunnel(self, sp, tun_name):
        prio = 10
        self.step.genStep("Adding Route policy rule %s to send the traffic via the underlay tunnel '%s' on %s." % (prio, tun_name, sp['name']))
        sp_sess = ApplianceSession(sp)
        res = sp_sess.execute("sh tunnel")
        sp_sess.close()
        tun_pri = re.findall(r"Tunnel %s\((.*)\)" % tun_name, res)[0]
        self.step.genInfo("Add route policy")
        nepk_id = self.gmsrest.getAppliancesNepk(sp['name'])
        cur_maps = getGmsRestSession(GmsRestURL.GMS_ROUTE_POLICY_GET % nepk_id)
        cur_maps['data']['map1']['prio'][prio] = {
                                                  "self": 10,
                                                  "comment": "",
                                                  "gms_marked": False,
                                                  "match": {
                                                    "0": {
                                                      "self": 0,
                                                      "acl": ""
                                                    }
                                                  },
                                                  "set": {
                                                    "0": {
                                                      "self": 0,
                                                      "auto_ena": False,
                                                      "auto_mod": "default",
                                                      "auto_overlay": 0,
                                                      "auto_prefif": "none",
                                                      "down_action": "drop",
                                                      "drop_ena": False,
                                                      "passthru_ena": False,
                                                      "passthru_shape_ena": True,
                                                      "peer": "",
                                                      "tun_pri": tun_pri
                                                    }
                                                  }
                                                }
        postGmsRestSession(GmsRestURL.GMS_ROUTE_POLICY_POST % nepk_id, cur_maps)
        self.step.genInfo("Added route-map")
        time.sleep(10)

    def remove_route_policy_rule(self, sp, prio):
        self.step.genStep("Removing Route policy rule %s on %s." % (prio, sp['name']))
        nepk_id = self.gmsrest.getAppliancesNepk(sp['name'])
        cur_maps = getGmsRestSession(GmsRestURL.GMS_ROUTE_POLICY_GET % nepk_id)
        cur_maps['data']['map1']['prio'].pop(str(prio), None)
        cur_maps['options']['merge'] = False
        postGmsRestSession(GmsRestURL.GMS_ROUTE_POLICY_POST % nepk_id, cur_maps)
        self.step.genInfo("Route policy rule %s removed on %s." % (prio, sp['name']))

    def tearDown(self):
        try:
            self.step.genInfo("Closing the SP sessions")
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
