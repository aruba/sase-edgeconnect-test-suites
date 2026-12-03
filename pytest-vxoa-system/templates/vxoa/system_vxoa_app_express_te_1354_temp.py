import lab_credentials
import time

from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
from templates.vxoa.system_vxoa_zscaler_orchestration_temp import SystemZscalerOrchTemp


class AppExpressTe1354Temp(SystemVxoaVRFTemp, SystemZscalerOrchTemp, FlowsHelpers):

    def init(self):
        pass

    def setUp(self):
        self.vrf_init()
        self.sps = ApMgmGlobals.getallAppliance()
        self.tb_components = ApMgmGlobals.getTestbed().testbed['components']
        self.spa = self.sps[0]
        self.spb = self.sps[1]
        self.spc = self.sps[2]
        self.spd = self.sps[3]
        # self.ecva_wanem_eth1 = self.tb_params['wanem-eth1']
        self.traffic_src1 = self.drive_data['traffic_src'][0]
        self.traffic_src2 = self.drive_data['traffic_src'][1]
        # self.traffic_src3 = self.drive_data['traffic_src'][2]
        # self.traffic_src4 = self.drive_data['traffic_src'][3]
        self.traffic_dst1 = self.drive_data['traffic_dst'][0]
        # self.traffic_dst2 = self.drive_data['traffic_dst'][1]
        # self.traffic_dst3 = self.drive_data['traffic_dst'][2]
        # self.traffic_dst4 = self.drive_data['traffic_dst'][3]
        self.flow_src_ip1 = self.drive_data['flow_src_ip'][0]
        self.flow_src_ip2 = self.drive_data['flow_src_ip'][1]
        # self.flow_src_ip3 = self.drive_data['flow_src_ip'][2]
        self.flow_dst_ip1 = self.drive_data['flow_dst_ip'][0]
        # self.flow_dst_ip2 = self.drive_data['flow_dst_ip'][1]
        # self.flow_dst_ip3 = self.drive_data['flow_dst_ip'][2]
        # self.flow_dst_ip4 = self.drive_data['flow_dst_ip'][3]
        # self.dnat_dest_ip1 = self.drive_data["dnat_dest_ip"][0]
        # self.dnat_dest_ip2 = self.drive_data["dnat_dest_ip"][1]
        # self.dnat_dest_ip3 = self.drive_data["dnat_dest_ip"][2]
        # self.dnat_dest_ip4 = self.drive_data["dnat_dest_ip"][3]

        self.loopback_int = self.drive_data["loopbacks"][0]
        self.loopback_ip_mask = self.drive_data["loopbacks"][1]
        self.Catchall = self.drive_data["BIO"][0]
        self.BIO1 = self.drive_data["BIO"][0]
        self.wan_labels_id = self.get_label_id()
        self.MPLS1 = self.wan_labels_id[self.drive_data['all_wan_labels'][0]]
        self.INET1 = self.wan_labels_id[self.drive_data['all_wan_labels'][2]]
        self.MPLS2 = self.wan_labels_id[self.drive_data['all_wan_labels'][1]]
        self.INET2 = self.wan_labels_id[self.drive_data['all_wan_labels'][3]]
        self.LTE = self.wan_labels_id[self.drive_data['all_wan_labels'][4]]
        self.label_MPLS1 = self.all_wan_labels[0]
        self.label_MPLS2 = self.all_wan_labels[1]
        self.label_INET1 = self.all_wan_labels[2]
        self.label_INET2 = self.all_wan_labels[3]
        self.label_LTE = self.all_wan_labels[4]
        self.label_Voice = self.all_lan_labels[0]
        self.label_Data = self.all_lan_labels[1]
        # self.apply_vrf_interface1 = self.dep_interfaces[3]  # lan0
        # self.apply_vrf_interface2 = self.dep_interfaces[5]  # lan1
        self.default_segment = self.all_segments[0]
        # self.blue_segment = self.all_segments[3]
        # self.red_segment = self.all_segments[1]
        # self.green_segment = self.all_segments[2]
        # self.blue_zone = self.drive_data['user_zones'][0]
        # self.red_zone = self.drive_data['user_zones'][1]
        # self.trust_zone = self.drive_data['user_zones'][0]
        # self.untrust_zone = self.drive_data['user_zones'][1]
        # self.untrust_lan_zone = self.drive_data['user_zones'][2]
        self.tgs_name = [self.traffic_src2, self.traffic_dst1]
        if self.tgs_name: self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        self.all_src_sess = []
        self.all_dst_sess = []
        # self.src_sess1 = self.tgs[0]['tgsess']
        # self.all_src_sess.append(self.src_sess1)
        self.src_sess2 = self.tgs[0]['tgsess']
        self.all_src_sess.append(self.src_sess2)
        self.dst_sess1 = self.tgs[1]['tgsess']
        self.all_dst_sess.append(self.dst_sess1)
        self.dst_ip = (lab_credentials.get('ip_0013'))
        self.traffic_src_sess = self.src_sess2
        self.traffic_dst_sess = self.dst_sess1
        self.appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.ecva_nepk = [app['nePk'] for app in self.appliances if app['hostName'] == self.spa['name']][0]
        self.ecvb_nepk = [app['nePk'] for app in self.appliances if app['hostName'] == self.spb['name']][0]
        self.ecvc_nepk = [app['nePk'] for app in self.appliances if app['hostName'] == self.spc['name']][0]
        self.ecvd_nepk = [app['nePk'] for app in self.appliances if app['hostName'] == self.spd['name']][0]
        self.nepks = [self.ecva_nepk, self.ecvb_nepk, self.ecvc_nepk, self.ecvd_nepk]

        self.init()  # Testcase specific init will override this
        self.beyond9400 = compareApplianceVersion(self.allspsessions[1], (lab_credentials.get('ip_0429')))
        self.beyond9000 = compareApplianceVersion(self.allspsessions[1], (lab_credentials.get('ip_0386')))
        # self.spa_init_org_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        # self.spb_init_org_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        # self.spc_init_org_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[2])
        self.Loopback_interface_name = "LOOPBACK"
        self.ecva_wan0_nexthop = self.tb_params['ECVA-WAN0-NEXTHOP']
        self.ecva_wan1_nexthop = self.tb_params['ECVA-WAN1-NEXTHOP']
        self.ecvb_wan0_nexthop = self.tb_params['ECVB-WAN0-NEXTHOP']
        self.default_subnet = ("0.0.0.0/0")
        self.dnsserversA = self.drive_data["dns_servers"][0]
        self.dnsserversB = self.drive_data["dns_servers"][1]
        self.wildcard_domains = "{},{}".format(self.drive_data["wildcard_domains"][0],
                                               self.drive_data["wildcard_domains"][1])
        self.test1_apps = self.drive_data["test1_apps"]
        self.test1_urls = self.drive_data["test1_urls"]
        self.test2_apps = self.drive_data["test2_apps"]
        self.test2_urls = self.drive_data["test2_urls"]
        self.test3_apps = self.drive_data["test3_apps"]
        self.test3_urls = self.drive_data["test3_urls"]
        self.test4_apps = self.drive_data["test4_apps"]
        self.test4_urls = self.drive_data["test4_urls"]
        self.app_group_name1 = self.drive_data["app_group_name"][0]
        self.app_group_name2 = self.drive_data["app_group_name"][1]
        self.app_group_name3 = self.drive_data["app_group_name"][2]
        self.app_group_name4 = self.drive_data["app_group_name"][3]
        self.ping_url_atlassian = self.drive_data["ping_urls"][0]
        self.ping_url_gotomeeting = self.drive_data["ping_urls"][1]
        self.ping_url_salesforce = self.drive_data["ping_urls"][2]
        self.ping_url_zoho = self.drive_data["ping_urls"][3]
        self.flow_ping_domain1 = self.drive_data["flow_ping_domain"][0]
        self.flow_ping_domain2 = self.drive_data["flow_ping_domain"][1]
        self.flow_ping_domain3 = self.drive_data["flow_ping_domain"][2]
        self.flow_ping_domain4 = self.drive_data["flow_ping_domain"][3]
        self.traffic_test1 = self.drive_data["traffic_files"][0]
        self.traffic_test2 = self.drive_data["traffic_files"][1]
        self.traffic_test3 = self.drive_data["traffic_files"][2]
        self.traffic_test4 = self.drive_data["traffic_files"][3]
        self.loopback_int = self.drive_data['loopbacks'][4]
        self.fw_mode_allow_all = self.drive_data["fw_modes"][0]
        self.fw_mode_harden = self.drive_data["fw_modes"][1]
        self.fw_mode_stateful = self.drive_data["fw_modes"][2]
        self.fw_mode_statefull_snat = self.drive_data["fw_modes"][3]
        self.qoe_excellent = self.drive_data["qoe"][0]
        self.qoe_good = self.drive_data["qoe"][1]
        self.qoe_fair = self.drive_data["qoe"][2]
        self.qoe_best_effort = self.drive_data["qoe"][3]
        self.zscaler_subscription = self.drive_data["zscaler_subscription"]
        self.zscaler_cloud = self.zscaler_subscription[0]
        self.zscaler_username = self.zscaler_subscription[1]
        self.zscaler_password = self.zscaler_subscription[2]
        self.zscaler_partnerkey = self.zscaler_subscription[3]
        self.zscaler_domain = self.zscaler_subscription[4]
        self.zscaler_polling_interval = self.zscaler_subscription[5]
        self.zscaler_primary_labels = self.drive_data["zscaler_primary_labels"]
        self.zscaler_backup_labels = self.drive_data["zscaler_backup_labels"]
        self.zscaler_secondary_labels = self.drive_data["zscaler_secondary_labels"]
        if self.zscaler_backup_labels == ['']:
            self.zscaler_backup_labels = []
        if self.zscaler_secondary_labels == ['']:
            self.zscaler_secondary_labels = []
        # self.location_subnets = self.drive_data["location_subnets"]
        self.step.genInfo("Completed Initial setup")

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
                            appIp['label'] = "" if not ipv4_label else str(
                                self.get_label_id(sp, "wan", label_name=ipv4_label))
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
                            'label': "" if not ipv4_label else str(self.get_label_id(sp, "wan", label_name=ipv4_label)),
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
                    modeIf["applianceIPs"][0]['label'] = "" if not ipv6_label else self.get_label_id(int_type="wan", label_names=[ipv6_label])[0]
                    modeIf["applianceIPs"][0]["harden"] = self.get_fwmode_id(fw_mode)

                    ipv4_intf = {'ip': "",
                                 'wanNexthop': "",
                                 'dhcp': True,
                                 'version': 4,
                                 'intf_mode': intf_mode,
                                 'label': "" if not ipv4_label else self.get_label_id(int_type="wan",
                                                                                      label_names=[ipv4_label])[0]
                                 }
                    modeIf["applianceIPs"].append(ipv4_intf)
                    break

        self.step.genInfo("Deployment data is: %s" % self.sp_deployment)
        appliancePostBySp(RestURL.DEPLOYMENT, self.sp_deployment, sp)

    def config_static_ip_on_wan_intf(self, sp, ip, nexthop, wan_intf='wan0', vlan=None, version=6, label_id="", fw_mode='Allow All', bw=4000):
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
                            appIp['label'] = label_id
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
                            'label': label_id,
                            'harden': self.get_fwmode_id(fw_mode)}
                sub_intf['maxBW']['outbound'] = bw
                self.step.genStep("Configuring vlan %s on %s interface with the static ip %s." % (vlan, wan_intf, ip))
                modeIf["applianceIPs"].append(sub_intf)

        else:
            for modeIf in self.sp_deployment["modeIfs"]:
                if modeIf["ifName"] == wan_intf:
                    self.step.genStep("Configuring '%s' interface with the static ip %s." % (wan_intf, ip))
                    if len(modeIf["applianceIPs"]) > 1:
                        del modeIf["applianceIPs"][1]
                    modeIf["applianceIPs"][0]['ip'] = ip
                    modeIf["applianceIPs"][0]['mask'] = mask
                    modeIf["applianceIPs"][0]['vlan'] = ""
                    modeIf["applianceIPs"][0]['wanNexthop'] = nexthop
                    modeIf["applianceIPs"][0]['dhcp'] = False
                    modeIf["applianceIPs"][0]['version'] = version
                    modeIf["applianceIPs"][0]['intf_mode'] = intf_mode
                    modeIf["applianceIPs"][0]['maxBW']['outbound'] = bw
                    modeIf["applianceIPs"][0]['label'] = label_id
                    modeIf["applianceIPs"][0]["harden"] = self.get_fwmode_id(fw_mode)
                    break

        self.step.genInfo("Deployment data is: %s" % self.sp_deployment)
        appliancePostBySp(RestURL.DEPLOYMENT, self.sp_deployment, sp)

    def config_dhcp_ip_on_wan_intf(self, sp, wan_intf='wan0', vlan=None, version=6, label_id=None, fw_mode='Allow All', bw=4000):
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
                            appIp['label'] = label_id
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
                            'label': label_id,
                            'harden': self.get_fwmode_id(fw_mode)}
                sub_intf['maxBW']['outbound'] = bw
                self.step.genStep("Configuring vlan %s on %s interface with the %s ip." % (vlan, wan_intf, intf_mode))
                modeIf["applianceIPs"].append(sub_intf)

        else:
            for modeIf in self.sp_deployment["modeIfs"]:
                if modeIf["ifName"] == wan_intf:
                    self.step.genStep("Configuring '%s' interface with the %s ip." % (wan_intf, intf_mode))
                    if len(modeIf["applianceIPs"]) > 1:
                        del modeIf["applianceIPs"][1]
                    modeIf["applianceIPs"][0]['ip'] = ""
                    modeIf["applianceIPs"][0].pop('mask', None)
                    modeIf["applianceIPs"][0]['wanNexthop'] = ""
                    modeIf["applianceIPs"][0]['dhcp'] = True
                    modeIf["applianceIPs"][0]['version'] = version
                    modeIf["applianceIPs"][0]['intf_mode'] = intf_mode
                    modeIf["applianceIPs"][0]['maxBW']['outbound'] = bw
                    modeIf["applianceIPs"][0]['label'] = label_id
                    modeIf["applianceIPs"][0]["harden"] = self.get_fwmode_id(fw_mode)
                    break

        self.step.genInfo("Deployment data is: %s" % self.sp_deployment)
        appliancePostBySp(RestURL.DEPLOYMENT, self.sp_deployment, sp)

    def configure_hub_site(self, sps=None, role=0):
        self.step.genStep("Configure network role for appliances")
        if sps is None:
            sps = self.sps
        for sp in sps:
            spid = self.getApplianceID(sp['name'])
            postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % spid, {"networkRole": role})

    def add_subnet(self, sp, subnet, internet_ip, interface=None, data=None, metric=50):
        self.step.genStep("Add subnet under route page")
        if data is None:
            data = {"prefix": {subnet: {"nhop": {internet_ip: {"interface": {interface: {
                "metric": metric, "zone_id": 65534, "vxlan": False}}}}}}}
        appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, data, sp)
        time.sleep(5)
        route_table = applianceGetBySp(RestURL.SUBNETS3_CONFIGURED, sp)
        self.step.genInfo(route_table)

    def del_subnets(self, sp):
        self.step.genStep("Delete subnet under route page")
        data = {"prefix": {}}
        appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, data, sp)
        time.sleep(5)

    # def del_subnets(self, sp, subnet, internet_ip, interface, subnets=None):
    #     self.step.genStep("Delete subnet under route page")
    #     if sp is None:
    #         sp = self.allspsessions[1]
    #     if subnets is None:
    #         if self.beyond9000:
    #             subnets = ['no subnet {} segment Default nexthop {} interface {}'.format(subnet, internet_ip, interface)]
    #         else:
    #             subnets = ['no subnet {} nexthop {} interface {}'.format(subnet, internet_ip, interface)]
    #     list(map(lambda x: sp.execute(x), subnets))

    def config_peer_priority(self, sp, peer_data):
        self.step.genInfo("Configure peer priority data.")
        self.step.genInfo("peer priority data: %s" % peer_data)
        peer_priority_data = appliancePostBySp(RestURL.PEER_PRIORITY2, peer_data, sp)
        self.step.genInfo(peer_priority_data)
        time.sleep(60)

    def remove_peer_priority(self, sps):
        self.step.genInfo("Remove peer priority data.")
        peer_data = {}
        for sp in sps:
            self.step.genStep("remove peer rpiority on appliance %s By Rest" % sp["name"])
            self.step.genInfo("peer priority data: %s" % peer_data)
            peer_priority_data = appliancePostBySp(RestURL.PEER_PRIORITY2, peer_data, sp)
            self.step.genInfo(peer_priority_data)

    def restore_deployment_using_rest(self, sp, deployment_payload):
        self.step.genStep("Restore %s deployment." % sp['name'])
        self.step.genInfo("Deployment data is: %s" % deployment_payload)
        appliancePostBySp(RestURL.DEPLOYMENT,deployment_payload, sp)

    def config_dns_proxy(self, sps=[], enable="true", loopback=None, serverA_caching='off', serverB_caching='off', serverA_addr=None, serverB_addr=None, serverA_domains=None, wildcard_domain=False):
        if not sps:
            sps = self.sps
        if serverA_addr is None:
            serverA_addr = self.dnsserversA_addr
        if serverB_addr is None:
            serverB_addr = self.dnsserversB_addr
        if wildcard_domain:
            serverA_domains = self.wildcard_domain
        elif serverA_domains is None:
            serverA_domains = self.dnsserversA_domain
        if loopback is None:
            loopback = self.loopbackint

        dnsproxy_data = {
            "0": {
                "enable": enable,
                "interface": loopback,
                "active": "map1",
                "profile": {
                    "profile_A": {
                        "servers": serverA_addr,
                        "caching": serverA_caching
                    },
                    "profile_B": {
                        "servers": serverB_addr,
                        "caching": serverB_caching
                    }
                },
                "domaingroup": {
                    "group_A": {
                        "domains": serverA_domains
                    }
                },
                "map": {
                    "map1": {
                        "prio": {
                            "10": {
                                "match": "domain_group:group_A",
                                "set": "profile_name:profile_A",
                                "comment": "",
                                "gms_marked": "false"
                            },
                            "65535": {
                                "match": "any",
                                "set": "profile_name:profile_B",
                                "comment": "",
                                "gms_marked": "false"
                            }
                        }
                    }
                }
            }
        }
        appliancePostBySp(RestURL.DNS_PROXY, dnsproxy_data, sps)

    def delete_dns_proxy(self, sp, vrf="Default"):
        self.step.genStep("Deleting DNS proxy for vrf %s" % vrf)
        seg_id = "0" if vrf == "Default" else self.get_segment_id(segment=vrf)
        tail_url = RestURL.DNS_PROXY_DELETE % seg_id
        applianceRestDeleteBySp(tail_url, sp)

    def enable_advance_stats_collection(self):
        """
        Enable advance stats collection

        """
        self.step.genInfo("Enable advance stats collection")
        resp = postGmsRestSession(GmsRestURL.STATS_COLLECTOR_ENABLE_ADVANCE, '')
        return resp

    def disable_legacy_stats_collection(self):
        """
        Disable legacy stats collection

        """
        self.step.genInfo("Disable legacy stats collection")
        resp = postGmsRestSession(GmsRestURL.STATS_COLLECTOR_DISABLE_LEGACY, "")
        return resp

    def get_stats_collection_migration_status(self):
        """
        Get migration status

        """
        self.step.genInfo("Get migration status")
        resp = getGmsRestSession(GmsRestURL.STATS_COLLECTOR_MIGRATION_STATUS)
        return resp

    def send_traffic(self, src_sess, traffic_file, url=None, itr=1):
        self.step.genStep("Sending traffic")
        # wget_output_file = "wget_output.txt"
        # cmd = "nohup wget {} > {} ".format(url, wget_output_file)
        # cmd = "curl -I -k https://{}".format(url)
        cmd = "nohup ./{} &".format(traffic_file)
        for i in range(itr):
            self.step.genInfo("sending wget traffic {}".format(cmd))
            src_sess.execute(cmd, timeout=5)

    def send_openssl_traffic(self, src_sess, urls):
        for url in urls:
            cmd = "nohup openssl s_client -connect {}:443 &".format(url)
            self.step.genInfo(cmd)
            src_sess.execute(cmd, timeout=10)

    def verify_app_express_group_summary(self, src_sess, urls, nepk, app_names, c_trans, status="Ping Optimal",
                                         user_qoe="Waiting for user traffic", ping_qoe="Excellent"):
        for i in range(40):
            src_sess.execute("ip route del default via {} dev eth0".format(self.tb_params['MGMT0-GATEWAY']))
            src_sess.execute("ip route add default via {} dev eth1".format(self.tb_params['ECVB-LAN2']))
            # postGmsRestSession(GmsRestURL.FLOW_RESET % (nepk), {"spIds":[]})
            self.send_openssl_traffic(src_sess, urls)
            output = self.get_app_express_group_state(nepk)
            self.step.genInfo("App summary: {}".format(output['data']))
            flag_list = []
            for app in app_names:
                for j in output['data']:
                    if j[2] == c_trans and j[6] == ping_qoe and j[0] == app.lower():
                        flag_list.append(True)
                        self.step.genInfo("App summary: {}".format(j))
                        break
            if len(app_names) == len(flag_list) and all(flag_list):
                break
            else:
                time.sleep(20)
        assert_true(len(app_names) == len(flag_list) and all(flag_list))

    def getFlowDetailRest(self, port=None, index=0, src_ip=None, dst_ip=None, dst_domain=None, sp=None):
        """
        Get flow details from rest api by specifying src/dst ip and port.
        """
        if src_ip is None:
            src_ip = self.src_ip
        if dst_ip is None:
            dst_ip = self.dst_ip
        if sp is None:
            sp = self.sp
        #assert port is not None, "Please provide valid port"
        if dst_domain is None:
            self.step.genInfo("Fetching flow details(src: %s, dst: %s, port: %s)." % (src_ip, dst_ip, port))
        else:
            self.step.genInfo("Fetching flow details(src: %s, dst: %s, port: %s)." % (src_ip, dst_domain, port))
        flow = sorted(self.flows, key=lambda x: x[28])[index]
        details = {}
        # fetching flow with flow id and seq id
        raw_info = applianceGetBySp(RestURL.FLOW_DETAILS2 % (flow[0], flow[1]), sp)
        for info in raw_info:
            for tab in list(info.keys()):
                tab = str(tab).strip()
                details[tab] = {}
                for sec in list(info[tab].keys()):
                    sec = str(sec).strip()
                    details[tab][sec] = {}
                    for dtl in info[tab][sec]:
                        for key in list(dtl.keys()):
                            details[tab][sec][str(key).strip()] = ' '.join(str(dtl[key]).replace('<br>', ' ').split())
        self.step.genInfo("Flow Detail Rest info: %s" % details)
        return details

    def createInterfaceLabel(self):
            self.step.genStep("Add LAN interface label Store.")
            labels = getGmsRestSession(GmsRestURL.GMS_INTERFACELABELS)
            labels['lan'].update({21: {'active': True, 'name': self.Loopback_interface_name, 'topology': 0}})
            self.step.genInfo(labels)
            postGmsRestSession(GmsRestURL.GMS_INTERFACELABELS, labels)

    def GetAppExpressGroupsData(self):
        return getGmsRestSession(GmsRestURL.APP_EXPRESS_GROUP_CONFIG)

    def delete_app_express_group(self, name=None):
        deleteGmsRestSession(GmsRestURL.APP_EXPRESS_DELETE_GROUP % name)

    def get_app_express_group_associated_with_appliance(self, group_name=None):
        return getGmsRestSession(GmsRestURL.APP_EXPRESS_GROUP_ASSOCIATION, group_name)

    def apply_app_express_groups(self, data=None):
        postGmsRestSession(GmsRestURL.APP_EXPRESS_GROUP_ASSOCIATION, data)

    def get_app_express_group_state(self, nepk):
        return getGmsRestSession(GmsRestURL.APP_EXPRESS_GROUP_STATE % nepk)

    def verify_app_express_group_state(self, src_sess, traffic_file, nepk, app_names, ae_group, c_trans, target_qoe="Good",
                                       status="User Optimal", user_qoe="Excellent", ping_qoe="Excellent"):
        final_flag = False
        for i in range(10):
            src_sess.execute("ip route del default via {} dev eth0".format(self.tb_params['MGMT0-GATEWAY']))
            output = self.get_app_express_group_state(nepk)
            flag_list = []
            for app in app_names:
                for j in output['data']:
                    if j[5] == user_qoe and j[0] == app.lower():
                        if j[1] == ae_group and j[2] == c_trans  and j[4] == target_qoe \
                                and j[6] == ping_qoe and j[9] == status:
                            flag_list.append(True)
                            self.step.genInfo("App summary: {}".format(j))
                            break
                        else:
                            flag_list.append(False)
            if len(app_names) == len(flag_list) and all(flag_list):
                final_flag = flag_list
                break
            else:
                self.send_traffic(src_sess, traffic_file)
                time.sleep(20)
        assert_true(len(app_names) == len(flag_list) and all(final_flag))

    def get_overlay_configs(self):
        return getGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG)

    def UpdateOverlay(self,id=None,data=None):
        putGmsRestSession(GmsRestURL.OVERLAYS_CONFIG_WITH_ID % id,data)


    def create_app_express_group(self, name=None, overlayId=None, src_loopback="LOOPBACK", targetQoE="EXCELLENT",
                                 eligibleTransportPaths=["local_breakout", "backhaul_via_overlay"],
                                 appExpressApps=None, segement=None):
        self.step.genStep("Create app express group")
        data = {
            "name": name,
            "targetQoE": targetQoE,
            "overlayId": overlayId,
            "eligibleTransportPaths": eligibleTransportPaths,
            "pingInterval": 10,
            "userQoEUpdateInterval": 1,
            "pingQoEUpdateInterval": 5,
            "sourceLoopbacks":[
                {
                    "loopbackName": src_loopback,
                    "segmentName": segement
                }
            ],
            "dnsServers": [(lab_credentials.get('ip_0385'))],
            "appExpressApps": appExpressApps,
            "useSystemDnsServer": False
        }
        self.step.genInfo(data)
        postGmsRestSession(GmsRestURL.APP_EXPRESS_GROUP_CONFIG, data)

    def waitAndVerifyFlows(self, sp=0, src_ip='', dst_ip='', port=0, exp_tn='',exp_tx_action='', wan_routing='', priority_in_map=0, expected=0, overlay='', wait_time=0):
        self.step.genStep('Check and verify flows on %s' % self.sps[sp]['name'])
        assert_true(self.verifyFlowsCount(expected, src_ip=src_ip, dst_ip=dst_ip, ports=[port], sp=self.sps[sp]))
        act_details = self.getFlowDetailRest(src_ip=src_ip, dst_ip=dst_ip, port=port, sp=self.sps[sp])
        act_details_general = act_details['General']
        expected_tx_action = exp_tx_action
        actual_tx_action = act_details_general['Route']['Tx Action']
        self.step.genInfo("Expected Tx Action:%s, Actual Tx Action: %s" % (expected_tx_action, actual_tx_action))
        assert_equal(expected_tx_action, actual_tx_action)
        expected_wan_routing = wan_routing
        actual_wan_routing = act_details_general['Route']['WAN routing']
        self.step.genInfo("Expected WAN routing:%s, Actual WAN routing:%s" % (expected_wan_routing, actual_wan_routing))
        assert_true(expected_wan_routing in actual_wan_routing, "Check for the WAN routing")
        expected_priority_in_map = priority_in_map
        sec_key = 'Priority in Map' if "Priority in Map" in act_details_general['Route'] else 'Priority in Map (ACL)'
        act_details_general['Route'][sec_key] = re.sub(r"\s.*\)", "", act_details_general['Route'][sec_key])
        actual_priority_in_map = act_details_general['Route'][sec_key]
        self.step.genInfo("Expected priority_in_map:%s, Actual priority_in_map:%s" % (expected_priority_in_map, actual_priority_in_map))
        assert_true(str(expected_priority_in_map) in actual_priority_in_map, "Check for the priority_in_map")
        expected_overlay=overlay
        actual_overlay = act_details_general['Route']['Overlay']
        self.step.genInfo("Expected Overlay:%s Actual Overlay:%s" % (expected_overlay,actual_overlay))
        assert_equal(expected_overlay,actual_overlay)
        expected_rx_action = exp_tn
        actual_rx_action = act_details_general['Route']['Rx Action']
        self.step.genInfo("Expected Rx Action:%s, Actual Rx Action: %s" % (expected_rx_action, actual_rx_action))
        assert_equal(expected_rx_action, actual_rx_action)

    def apply_loopback_orchestration(self):
        self.step.genInfo("Add Loopback orchestration")
        self.loopback_data = {
                  "0": {
                    "loopbackPool": (lab_credentials.get('ip_0449') + "/24"),
                    "interfaces": {
                      "20001": {
                        "mgmtIp": False,
                        "label": "4",
                        "zone": 0
                      }
                    }
                  }
                }
        self.step.genInfo(self.loopback_data)
        postGmsRestSession(GmsRestURL.LOOPBACK_ORCH,self.loopback_data)

    def delete_loopback_orchestration(self):
        self.step.genStep("Delete the loopback orchestrator entry")
        postGmsRestSession(GmsRestURL.LOOPBACK_ORCH, {})

    # def delete_overlays(self):
    #     self.step.genInfo("Deleting all overlays")
    #     available_overlays=getGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG)
    #     overlay_ids=[]
    #     for i in available_overlays:
    #         overlay_ids.append(i['id'])
    #     self.delete_overlay_association()
    #     for j in overlay_ids:
    #         deleteGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG_ID % j)
    #         time.sleep(20)
    #
    # def delete_overlay_association(self):
    #     self.step.genInfo("Remove the overlay association with the appliances")
    #     association_data=getGmsRestSession(GmsRestURL.GMS_OVERLAYS_ASSOCIATION)
    #
    #     for overlay_id in association_data:
    #         for nepk in association_data[overlay_id]:
    #                 deleteGmsRestSession(GmsRestURL.GMS_OVERLAYS_ASSOCIATION_ID_NEPK  % (overlay_id,nepk))
    #                 time.sleep(10)
    #
    # def overlay_association(self):
    #     overlay_data=getGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG)
    #     overlay_id=overlay_data[0]['id']
    #     self.overlay_association_data=[
    #                           {
    #                             "nePk": "0.NE",
    #                             "overlayId": overlay_id
    #                           },
    #                           {
    #                             "nePk": "1.NE",
    #                             "overlayId": overlay_id
    #                           }
    #                         ]
    #     self.step.genInfo(self.overlay_association_data)
    #     postGmsRestSession(GmsRestURL.GMS_OVERLAYS_ASSOCIATION,self.overlay_association_data)


    def create_wan_labels_appliances(self):
        self.step.genInfo("Adding labels on the appliances")
        self.appliance_data = ApMgmGlobals.getallAppliance()
        self.sps = ApMgmGlobals.getallAppliance()
        for i in range (0,len(self.sps)):
            self.update_deployment_profile(sp=self.sps[i],label_update=True,labels=self.dep_labels,interfaces=self.dep_interfaces,fwmodes=self.dep_fwmodes,zones=self.dep_zones)
            time.sleep(20)


    def add_default_route(self):
        self.step.genInfo("Adding routes in the tg")

        try:
            self.tgs = createSpecificTgInfos("pdata-tga1", 'full')
            self.tgs[0]['tgsess'].execute("route add default gw %s" % self.tb_data['components']['pdata-ecva']['mgmt_addr'])
            self.tgs[0]['tgsess'].execute("route add default gw %s" % self.tb_para['ecva_lan0_ip'])
        except Exception as e:
            self.step.genInfo(e)
        self.step.genInfo("Adding default route in ecvb")
        self.sps = GmsTestGlobals().getTestbed().SPs()
        for i in range(0,len(self.sps)):
            if self.sps[i]['name']=='pdata-ecvb':
                spsessions_ecvb = ApplianceSession(self.sps[i])
        output=spsessions_ecvb.execute(("subnet 0.0.0.0/0  segment Default metric 50"))
        self.step.genInfo(output)

    def get_fwmode_id(self, fw_mode):
        fwmode_ids = {"Allow All": 0,
                      "Harden": 1,
                      "Stateful": 2,
                      "Stateful+SNAT": 3}
        assert fw_mode in fwmode_ids, "Fwmode %s is not a valid mode, please use any fwmode from the list %s." % (fw_mode, list(fwmode_ids.keys()))
        return fwmode_ids[fw_mode]

    def configure_geo_location_appliance(self, nepk):
        self.step.genStep("Configure geo location for appliance")
        conf_wizard_data = {"preconfigId": "", "wizardData": {"applianceExtraInfo": {
            "location": {"address": "", "city": "Mountain View", "state": "California", "zipCode": "94039",
                         "country": "US"}, "contact": {},
            "overlaySettings": {"ipsecUdpPort": "12000", "isUserDefinedIPSecUDPPort": False}},
                                                              "coordinates": {"latitude": 37.3899997,
                                                                              "longitude": -122.079998},
                                                              "overlayRegion": 0, "subnets": {
                "options": {"auto_subnet": {"self": True, "add_local_lan": True, "add_local_wan": True}},
                "data": {"prefix": {}}}, "overlays": [1], "templates": [], "loopback": {}}}
        postGmsRestSession(GmsRestURL.GMS_APPLIANCEWIZARD_APPLY_ID % nepk, conf_wizard_data)

    def configure_zscaler_interface_tunnel_settings(self, label_list=None, mode="ipsec"):
        label_ids = self.get_label_id(label_names=label_list, int_type="wan")
        self.step.genStep("Configure tunnel mode to %s for labels %s" % (mode, label_list))
        data = getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ZSCALER_INTERFACE_TUNNELSETTING)
        logging.info("Current tunnel settings: %s\n" % data)
        for k, v in data.items():
            if k in label_ids:
                data[k]["mode"] = mode
        logging.info("Data being posted: %s\n" % data)
        #postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ZSCALER_INTERFACE_TUNNELSETTING, data)
