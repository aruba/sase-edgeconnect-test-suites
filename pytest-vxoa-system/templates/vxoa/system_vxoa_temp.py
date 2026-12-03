from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
import re
import time
import lab_credentials
import copy


class SystemVxoaTemp(FlowsHelpers, object):
    """
    This is a generic template to configure common methods used by all testcases
    6. Add zones
    7. Get Zones
    9. Update deployment profile
    10. Enable subnet sharing
    11. Add loopback
    12. Get flow details

    author: srath
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)

    def base_init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.step.genStep("Started Initial setup")
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.dep_interfaces = self.drive_data['dep_interfaces']
        self.dep_labels = self.drive_data['dep_labels']
        self.dep_fwmodes = self.drive_data['dep_fwmodes']
        self.dep_zones = self.drive_data['dep_zones']
        self.all_zones = self.drive_data['all_zones']
        self.all_segments = self.drive_data['all_segments']
        self.all_lan_labels = self.drive_data['all_lan_labels']
        self.all_wan_labels = self.drive_data['all_wan_labels']
        self.loopbackint = self.drive_data['loopbacks'][0]
        loopbackipmask = self.drive_data['loopbacks'][1]
        self.loopbackip = loopbackipmask.split("/")[0]
        self.loopbackmask = loopbackipmask.split("/")[1]
        self.loopbackzone = self.drive_data['loopbacks'][2]
        self.flow_index = 0
        self.flow_count = 1
        self.allspsessions = []
        self.spsession = {}
        self.gmsrest = GmsRest()
        self.sps = ApMgmGlobals.getallAppliance()
        for sp in self.sps:
            app_sess = ApplianceSession(sp)
            self.allspsessions.append(app_sess)
            self.spsession[sp['name']] = app_sess
        self.beyond9200 = compareApplianceVersion(self.spsession[self.sps[0]['name']], (lab_credentials.get('ip_0412')))

    def validate_supported_release(self, sps=None, supported_release=None):
        '''
        This is to validate and ignore testcase execution for releases for which it is not supported.
        :param supported_release: base release/build, from which onwards testcase is supported
        Author: rbaranwal
        '''
        self.step.genInfo("Verifying supported release before executing the testcase")
        if sps is None:
            sps = self.sps
        assert supported_release, "Mandatory Value missing for minimum supported release"
        for sp in sps:
            sess = self.spsession[sp['name']]
            assert_true(compareApplianceVersion(sess, supported_release),
                        "This testcase is not supported for current appliance build on appliance %s, "
                        "Supported only for %s+ builds" % (sp['name'], supported_release))
        self.step.genInfo("Supported release verification complete")

    def add_zones(self, zones=None):
        self.step.genStep("Adding Firewall zones")
        if zones is None:
            zones = self.all_zones
        zones_nextid_data = getGmsRestSession(GmsRestURL.ZONES_NEXTID)
        zone_next_id = int(zones_nextid_data["nextId"])
        zone_data ={}
        for zone in zones:
            zone_data[str(zone_next_id)] = {"name": zone}
            zone_next_id += 1
        postGmsRestSession(GmsRestURL.ZONES, zone_data)
        self.step.genInfo("Waiting for zone settings to get pushed to all appliances")
        time.sleep(90)  # waiting for zone setting to get push to all appliances from orchestrator
        self.step.genInfo("Firewall zones added")

    def get_zones(self, vrfzones=False):
        self.step.genStep("Fetching existing Firewall zones")
        if not vrfzones:
            zones = getGmsRestSession(GmsRestURL.ZONES)
        else:
            zones = getGmsRestSession(GmsRestURL.ALLVRFZONES)
        self.step.genInfo("Existing Firewall zones retrieved")
        return zones

    def delete_zones(self, zones=None):
        if zones is None:
            # Delete all zones
            zone_data = {}
        else:
            zone_data = getGmsRestSession(GmsRestURL.ZONES)
            for zone in zones:
                for zone_id, zone_name in zone_data.copy().items():
                    if zone_name['name'] == zone:
                        del zone_data[zone_id]
                        break
        postGmsRestSession(GmsRestURL.ZONES, zone_data)

        
    def _add_Lan_WAN_label(self, interface=None,sp=None,lable=None,type=None ):
        label_id=self.get_label_id(label_names=[lable], int_type=type)
        self.output = applianceGetBySp(RestURL.DEPLOYMENT, sp)
        status=False
        for j,i in enumerate(self.output["modeIfs"]):
            if i["ifName"] == interface:
                self.output["modeIfs"][j]["applianceIPs"][0]["label"]=label_id[0]
                status=True
            else:
                continue
        appliancePostBySp(tail_url=RestURL.DEPLOYMENT, data=self.output, sp=sp)
        return status

    def update_deployment_profile(self, sp=None, all_update=True, vrf_update=False, label_update=False, fwmode_update=False, zone_update=False, ip_update=False, nexthop_update=False, interfaces=None, labels=None, fwmodes=None, vrfs=None, zones=None, ips=None, mask=None, next_hops=None, sub_int_update=False, sub_interfaces=None, add_vlan_id=False, vlan_update=False, nat_update=False, nat_configs=None,dual_stack=False):
        '''
        Sample sub_interfaces argument value.
        sub_interfaces = [
                        {"phy_interface" : "wan0",
                         "label" : "MPLS1",
                         "fwmode" : "Allow All",
                         "zone" : "Default",
                         "vlan" : 1},
                         {"phy_interface" : "wan1",
                         "label" : "INET1",
                         "fwmode" : "Allow All",
                         "zone" : "zone1",
                         "vlan" : 1}
                         ]
        '''
        self.step.genStep("Updating Deployment profile for %s" % str(sp['name']))
        if sp is None:
            sp = self.sp
        if interfaces is None:
            interfaces = self.dep_interfaces
        if labels is None:
            labels = self.dep_labels
        if fwmodes is None:
            fwmodes = self.dep_fwmodes
        if vrf_update:
            if vrfs is None:
                vrfs = self.dep_vrfs
        if zones is None and all_update:
            zones = self.dep_zones
        if sub_int_update is True:
            assert sub_interfaces is not None, "Please provide valid sub_interfaces"
        if ip_update is True:
            assert ips is not None, "please provide ip addresses to be updated"
        if nexthop_update is True:
            assert next_hops is not None, "please provide nexthops to be updated"
        if nat_update is True:
            assert nat_configs is not None, "please provide behindNat values to be updated"

        fwmode_ids = {"AllowAll": 0,
                      "Harden": 1,
                      "Stateful": 2,
                      "StatefulSNAT": 3}
        label_ids = []
        vrf_ids = []
        zone_ids = []
        dep_profile = applianceGetBySp(RestURL.DEPLOYMENT, sp)
        int_labels = applianceGetBySp(RestURL.INTERFACES_LABELS, sp)
        lan_labels = int_labels["lan"]
        wan_labels = int_labels["wan"]
        if vrf_update:
            all_vrfs = applianceGetBySp(RestURL.VRF_SEGMENTS, sp)
        all_zones = applianceGetBySp(RestURL.ALL_ZONES, sp)

        for label in labels:
            if label == "NoLabel":
                label_ids.append("")
            else:
                for label_id, label_name in list(lan_labels.items()):
                    if label == label_name:
                        label_ids.append(label_id)
                        break
                for label_id, label_name in list(wan_labels.items()):
                    if label == label_name:
                        label_ids.append(label_id)
                        break
        if vrf_update:
            for i in range(len(vrfs)):
                vrf = vrfs[i]
                for vrf_id, vrf_data in list(all_vrfs.items()):
                    if vrf == vrf_data["name"]:
                        vrf_ids.append(vrf_id)
                        break
            zone_ids = zones
        else:
            if zone_update or all_update:
                for zone in zones:
                    if zone == "Default":
                        zone_ids.append(0)
                    else:
                        for zone_id, zone_data in list(all_zones.items()):
                            if zone == zone_data["name"]:
                                zone_ids.append(zone_id)
                                break
        dep_interfaces = dep_profile["modeIfs"]
        for i in range(len(interfaces)):
            intfs_name = interfaces[i]
            int_detail_list = []
            self.step.genInfo("interface:" + intfs_name)
            for dep_int in dep_interfaces:
                if intfs_name == dep_int["ifName"]:
                    int_detail_list = dep_int["applianceIPs"]
                    break
            if len(int_detail_list) == 0:
                self.step.genInfo("interface %s not present in deployment page. so skipping" % intfs_name)
                continue
            if sub_int_update is False and dual_stack is False:
                int_detail = int_detail_list[0]
                if all_update is True:
                    if int_detail["label"] != str(label_ids[i]):
                        int_detail["label"] = str(label_ids[i])
                    if vrf_update and "wan" not in intfs_name and int_detail["vrf"] != int(vrf_ids[i]):
                        int_detail["vrf"] = int(vrf_ids[i])
                    if int_detail["harden"] != int(fwmode_ids[fwmodes[i]]) and "wan" in intfs_name:
                        int_detail["harden"] = int(fwmode_ids[fwmodes[i]])
                    if int_detail["zone"] != int(zone_ids[i]):
                        int_detail["zone"] = int(zone_ids[i])
                else:
                    if vrf_update is True and "wan" not in intfs_name:
                        int_detail["vrf"] = int(vrf_ids[i])
                    if label_update is True:
                        int_detail["label"] = str(label_ids[i])
                    if fwmode_update is True and "wan" in intfs_name:
                        int_detail["harden"] = int(fwmode_ids[fwmodes[i]])
                    if zone_update is True:
                        int_detail["zone"] = int(zone_ids[i])
                    if ip_update is True:
                        int_detail["ip"] = ips[i]
                        if mask:
                            int_detail['mask'] = mask[i]
                    if nexthop_update is True:
                        int_detail["wanNexthop"] = next_hops[i]
                    if nat_update is True:
                        int_detail["behindNAT"] = nat_configs[i]
            elif sub_int_update is False and dual_stack is True:
                int_detail = int_detail_list[1]
                if all_update is True:
                    if int_detail["label"] != str(label_ids[i]):
                        int_detail["label"] = str(label_ids[i])
                    if vrf_update and "wan" not in intfs_name and int_detail["vrf"] != int(vrf_ids[i]):
                        int_detail["vrf"] = int(vrf_ids[i])
                    if int_detail["harden"] != int(fwmode_ids[fwmodes[i]]) and "wan" in intfs_name:
                        int_detail["harden"] = int(fwmode_ids[fwmodes[i]])
                    if int_detail["zone"] != int(zone_ids[i]):
                        int_detail["zone"] = int(zone_ids[i])
                else:
                    if vrf_update is True and "wan" not in intfs_name:
                        int_detail["vrf"] = int(vrf_ids[i])
                    if label_update is True:
                        int_detail["label"] = str(label_ids[i])
                    if fwmode_update is True and "wan" in intfs_name:
                        int_detail["harden"] = int(fwmode_ids[fwmodes[i]])
                    if zone_update is True:
                        int_detail["zone"] = int(zone_ids[i])
                    if ip_update is True:
                        int_detail["ip"] = ips[i]
                        if mask:
                            int_detail['mask'] = mask[i]
                    if nexthop_update is True:
                        int_detail["wanNexthop"] = next_hops[i]
                    if nat_update is True:
                        int_detail["behindNAT"] = nat_configs[i]
            else:
                subint_count = 0
                for sub_int in sub_interfaces:
                    if sub_int["phy_interface"] == intfs_name:
                        subint_count += 1
                        int_detail = int_detail_list[subint_count]
                        #sub_label = sub_int["label"]
                        sub_label = sub_int.get("label")
                        if vrf_update and "wan" not in sub_int["phy_interface"]:
                            sub_vrf = sub_int["vrf"]
                        #sub_fwmode = sub_int["fwmode"]
                        sub_fwmode = sub_int.get("fwmode")
                        sub_zone = sub_int["zone"]
                        if sub_label == "NoLabel":
                            sub_label_id = ""
                        for label_id, label_name in list(lan_labels.items()):
                            if sub_label == label_name:
                                sub_label_id = label_id
                                break
                        for label_id, label_name in list(wan_labels.items()):
                            if sub_label == label_name:
                                sub_label_id = label_id
                                break
                        sub_zone_id = sub_zone    #addded
                        if vrf_update and "wan" not in sub_int["phy_interface"]:
                            for vrf_id, vrf_data in list(all_vrfs.items()):
                                if sub_vrf == vrf_data["name"]:
                                    sub_vrf_id = vrf_id
                                    break
                            #sub_zone_id = sub_zone
                        else:
                            if sub_zone == "Default":
                                sub_zone_id = 0
                            else:
                                for zone_id, zone_data in list(all_zones.items()):
                                    if sub_zone == zone_data["name"]:
                                        sub_zone_id = zone_id
                                        break
                        #sub_fwmode_id = fwmode_ids[sub_fwmode]
                        sub_fwmode_id = fwmode_ids.get(sub_fwmode)
                        if all_update is True:
                            if int_detail["label"] != str(sub_label_id):
                                int_detail["label"] = str(sub_label_id)
                            if vrf_update and "wan" not in sub_int["phy_interface"] and int_detail["vrf"] != int(sub_vrf_id):
                                int_detail["vrf"] = int(sub_vrf_id)
                            #if int_detail["harden"] != int(sub_fwmode_id):
                            if sub_fwmode_id is not None and int_detail["harden"] != int(sub_fwmode_id) and "wan" in sub_int["phy_interface"]:
                                int_detail["harden"] = int(sub_fwmode_id)
                            if int_detail["zone"] != int(sub_zone_id):
                                int_detail["zone"] = int(sub_zone_id)
                            if add_vlan_id is True and int_detail["vlan"] != int(sub_int["vlan"]):
                                int_detail["vlan"] = int(sub_int["vlan"])
                        else:
                            if vrf_update is True and "wan" not in sub_int["phy_interface"]:
                                int_detail["vrf"] = int(sub_vrf_id)
                            if label_update is True:
                                int_detail["label"] = str(sub_label_id)
                            #if fwmode_update is True:
                            if fwmode_update is True and sub_fwmode_id is not None  and "wan" in sub_int["phy_interface"]:
                                int_detail["harden"] = int(sub_fwmode_id)
                            if zone_update is True:
                                int_detail["zone"] = int(sub_zone_id)
                            if vlan_update is True:
                                int_detail["vlan"] = int(sub_int["vlan"])

        appliancePostBySp(RestURL.DEPLOYMENT, dep_profile, sp)
        self.step.genInfo("Deployment profile updated for %s" % str(sp['name']))

    def enableSubnetSharing(self, sps=None, add_local_lan=True, add_local_wan=True, add_local_metric=0, rtmap_to_subshare="default_rtmap_to_subsh",
                                     add_local_communities=False, local_communities="", local_asn_filter=False):
        self.step.genStep("Enabling Subnet sharing for all SPs")
        if sps is None:
            sps = self.sps
        self.beyond901 = compareApplianceVersion(self.spsession[self.sps[0]['name']], "9.0.1")
        if self.beyond901:
            subnet_data = {"auto_subnet": {"self": True, "vrf": { "0" : {"add_local_lan": add_local_lan, "add_local_wan": add_local_wan, "add_local_metric": add_local_metric,
                            "rtmap_to_subshare": "default_rtmap_to_subsh", "add_local_communities": add_local_communities,
                            "local_communities": local_communities, "local_asn_filter": local_asn_filter}}}}
        else:
            subnet_data = {"auto_subnet": {"self": True, "add_local_lan": add_local_lan, "add_local_wan": add_local_wan, "add_local_metric": add_local_metric,
                            "rtmap_to_subshare": "default_rtmap_to_subsh", "add_local_communities": add_local_communities,
                            "local_communities": local_communities, "local_asn_filter": local_asn_filter}}
        list(map(lambda x: appliancePostBySp(RestURL.SYSTEM, subnet_data, x), sps))
        self.step.genInfo("Subnet sharing enabled for all SPs")

    def addloopback(self, sps=None, interface=None, ip=None, mask=None, label=None, zone=None, vrf=None, add_vrf=False, multiple=False, loopback_data=None):
        self.step.genStep("Adding Loopback interface for all SPs")
        if sps is None:
            sps = self.sps
        zone_id = 0
        if multiple:
            assert loopback_data is not None, "Loopback data can't be None if multiple option is True"
            '''
            loopback_data should be given in this format if add_vrf is False
            loopback_data = {
            interface1:{
                "admin": 'true', 
                "ipaddr": ip, 
                "nmask": mask, 
                "label": label_name, 
                "zone": zone_name},
            interface2:{
                "admin": 'true', 
                "ipaddr": ip, 
                "nmask": mask, 
                "label": label_name, 
                "zone": zone_name},
            }
            '''
            if not add_vrf:
                all_zones = applianceGetBySp(RestURL.ALL_ZONES, sps[0])
                for int_name, int_data in list(loopback_data.items()):
                    for key, zone_data in list(all_zones.items()):
                        if int_data['zone'] == zone_data["name"]:
                            zone_id = key
                            int_data['zone'] = zone_id
                            break
        else:
            if interface is None:
                interface = self.loopbackint
            if ip is None:
                ip = self.loopbackip
            if mask is None:
                mask = self.loopbackmask
            if zone is None:
                zone = self.loopbackzone
            if label is None:
                label = ""

            if add_vrf:
                vrf_id = vrf
                zone_id = zone
            else:
                all_zones = applianceGetBySp(RestURL.ALL_ZONES, sps[0])
                for key, zone_data in list(all_zones.items()):
                    if zone == zone_data["name"]:
                        zone_id = key
                        break
            if add_vrf:
                loopback_data = {interface: {"admin": 'true', "ipaddr": ip, "nmask": mask, "label": label, "zone": zone_id, "vrf_id": vrf_id}}
            else:
                loopback_data = {interface: {"admin": 'true', "ipaddr": ip, "nmask": mask, "label": label, "zone": zone_id}}
        self.step.genInfo(str(loopback_data))
        list(map(lambda x: appliancePostBySp(RestURL.LOOPBACK, loopback_data, x), sps))
        self.step.genInfo("Loopback interface added for all SPs")

    def verifyFlowsCount(self, expected, loops=10, interval=10, ports=None, protocol=None, sp=None, src_ip=None, dst_ip=None, dst_domain=None, ended_flow=False, end_time='5m'):
        """
        Verify count for flow with specified src/dst ips and port is as expected.
        """
        if src_ip is None:
            src_ip = self.src_ip
        if dst_ip is None:
            dst_ip = self.dst_ip
        if sp is None:
            sp = self.sp
        if ports is None:
            ports = self.ports

        self.step.genInfo("Verifying %s flows are generated(src: %s, dst:%s, ports: %s)." % (expected, src_ip, dst_ip, ports))
        for i in range(loops):
            self.step.genInfo("looping")
            if ended_flow:
                assert end_time in ["5m","1hr","4hr", "24hr"], "end time should be a value from 5m,1hr,4hr or 24hr"
                flows_rest = applianceGetBySp(RestURL.ENDED_FLOWS % end_time, sp)['flows']
            else:
                flows_rest = applianceGetBySp(RestURL.FLOWS, sp)['flows']
            self.step.genInfo(flows_rest)
            self.flows = []
            if ports is None:
                if dst_domain is None:
                    self.flows += [x for x in flows_rest if [src_ip, dst_ip] == [x[9], x[16]]]
                else:
                    self.flows += [x for x in flows_rest if sorted([src_ip, dst_domain]) == sorted([x[9], x[45]])]
            else:
                if dst_domain is None:
                    for port in ports:
                        self.flows += [x for x in flows_rest if str(port) in [str(x[10]), str(x[17])] and sorted([src_ip, dst_ip]) == sorted(
                                [x[9], x[16]])]
                else:
                    for port in ports:
                        self.flows += [x for x in flows_rest if port in [str(x[10]), str(x[17])] and sorted([src_ip, dst_domain]) == sorted(
                                [x[9], x[45]])]
            if protocol != None:
                self.flows = [x for x in self.flows if protocol == x[26]]
            if expected is None:
                return True
            elif expected == 0:
                assert_equal(len(self.flows), expected, "Found %s flows. Expected %s flows." % (str(len(self.flows)), str(expected)))
                return True
            if len(self.flows) >= expected:
                return True
            else:
                self.step.genInfo("Found %s flows. Expected %s flows." % (str(len(self.flows)), str(expected)))
            logging.info("---------Loop %s: %s." % (i + 1, self.flows))
            time.sleep(interval)
        return False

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
        flow = sorted(self.flows, key=lambda x: x[0])[index]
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

    def verifyFlowDetail(self, src_ip=None, dst_ip=None, dst_domain=None, sp=None, port=None, multiple_details=False, expected_flow_details=None, section='General', sub_section=None, flow_field=None, value=None, loops=10, interval=10, ended_flow=False, end_time='5m'):
        """
        Verify flow detail for specific flows
        if multiple_details is True, user has to provide details in following format (example)
        expected_flow_details = [
                                {'section' : 'General',
                                 'sub_section' : 'Segments',
                                 'flow_field' : 'Source Segment',
                                 'value' : 'red'
                                },
                                {'section' : 'NAT',
                                 'sub_section' : 'LAN SNAT',
                                 'flow_field' : 'NAT IP',
                                 'value' : '<redacted-ip>'
                                }]
        """
        if src_ip is None:
            src_ip = self.src_ip
        if dst_ip is None:
            dst_ip = self.dst_ip
        if sp is None:
            sp = self.sp
        if port is not None:
            port=port if isinstance(port,list) else [str(port)]
        self.step.genStep("Verifying Flow Detail for specific flow on %s" % sp['name'])
        if(self.verifyFlowsCount(self.flow_count, ports=port, src_ip=src_ip, dst_ip=dst_ip, dst_domain=dst_domain, sp=sp, loops=loops, interval=interval, ended_flow=ended_flow, end_time=end_time)):
            if self.flow_count > 0:
                flow_detail = self.getFlowDetailRest(port, self.flow_index, src_ip=src_ip, dst_ip=dst_ip, dst_domain=dst_domain, sp=sp)
                if multiple_details:
                    assert expected_flow_details is not None, "A list of flow details(dictionary) expected"
                    for details in expected_flow_details:
                        try:
                            act_details = flow_detail[details['section']]
                            if details['flow_field'] in ["Source Zone", "Dest Zone"]:
                                if details['flow_field'] not in act_details[details['sub_section']].keys():
                                    details['flow_field'] = "Flow " + details['flow_field']

                            if details.get('verify_substring') is not None and details['value'] in act_details[details['sub_section']][details['flow_field']]:
                                self.step.genInfo("Required flow Detail for specific flow substring found")
                            elif act_details[details['sub_section']][details['flow_field']] == details['value']:
                                self.step.genInfo("Required flow Detail for specific flow found")
                            else:
                                self.step.genInfo("Following flow Detail for specific flow not found")
                                self.step.genInfo(str(details))
                                self.step.genInfo("The found value is %s" % str(act_details[details['sub_section']][details['flow_field']]))
                                return False
                        except KeyError as e:
                            self.step.genInfo("Following flow Detail for specific flow not found")
                            self.step.genInfo(str(details))
                            self.step.genInfo(e)
                            return False
                    return True
                else:
                    assert sub_section is not None, "Please provide valid sub_section"
                    assert flow_field is not None, "Please provide valid flow_field"
                    assert value is not None, "Please provide valid value to be verified"
                    act_details = flow_detail[section]
                    if act_details[sub_section][flow_field] == value:
                        self.step.genInfo("Required flow Detail for specific flow found")
                        return True
                    else:
                        self.step.genInfo("Required flow Detail for specific flow not found")
                        return False
            else:
                assert_equal(len(self.flows), self.flow_count, "Found {} flows. Expected {} flows.".format(
                    len(self.flows), self.flow_count))
                return True


    def resetFlows(self, spsessions=[]):
        """
        Reset all flows
        """
        self.step.genStep("Resetting flows.")
        if not spsessions:
            spsessions = self.allspsessions
        for spsession in spsessions:
            spsession.execute("active-flows reset-all")
        time.sleep(3)
        self.step.genInfo("Flows reset done.")

    def sendallTraffic(self, ssh_key=None, src=None, dst=None, src_ip=None, dst_ip=None, src_ssh_key=None,
                       dst_ssh_key=None, translated_dst_ip=None,
                       ping=True, ping_sp=False, tcp_ports=[], udp_ports=[], http=False, https=False, url=None,
                       translated_tcp_ports=[], translated_udp_ports=[], tcp_traffic_duration=500,
                       udp_traffic_duration=1000, src_type='tg', dst_type='tg', wanem_ip=None,
                       internet_ip=None, ping_int=None, seg=None, use_only_seg=False, http_int=None, curl_count=1,
                       save_output='no',output_file_name='out.txt', bandwidth=None, wget=False, ipv6_traffic=False):
        """
        Send icmp, tcp, udp traffic from src to dst
        author:srath
        Modification: Anil Rao (5 Apr 2021)
        Modification details: Added SP traffic scenario and ping_sp argument which when True, starts traffic from SP
                -seg option to ping from respective segment, use_only_seg option to use only -seg option during ping
        """
        if src_type == dst_type == 'tg':
            tgs_name = [src, dst]
            if src_ssh_key and dst_ssh_key:
                tgs = createSpecificTgInfos([src], 'full', ssh_private_key=src_ssh_key)
                tgs.append(createSpecificTgInfos([dst], 'full', ssh_private_key=dst_ssh_key)[0])
            elif src_ssh_key and not dst_ssh_key:
                tgs = createSpecificTgInfos([src], 'full', ssh_private_key=src_ssh_key)
                tgs.append(createSpecificTgInfos([dst], 'full')[0])
            elif dst_ssh_key and not src_ssh_key:
                tgs = createSpecificTgInfos([src], 'full')
                tgs.append(createSpecificTgInfos([dst], 'full', ssh_private_key=dst_ssh_key)[0])
            else:
                tgs = createSpecificTgInfos(tgs_name, 'full', ssh_private_key=ssh_key)
            self.traffic_src_sess = tgs[0]['tgsess']
            self.traffic_dst_sess = tgs[1]['tgsess']
            if src_ip is None:
                src_ip = tgs[0]['datapath_ip']
            if dst_ip is None:
                dst_ip = tgs[1]['datapath_ip']
        else:
            wanems = unittest_globals.UnitTestGlobals.getTestbed().WEs()
            if src_type == 'tg':
                tgs_name = [src]
                tgs = createSpecificTgInfos(tgs_name, 'full', ssh_private_key=ssh_key)
                self.traffic_src_sess = tgs[0]['tgsess']
                if src_ip is None:
                    src_ip = tgs[0]['datapath_ip']
            elif src_type == 'wanem':
                for wanem in wanems:
                    if src in wanem['name']:
                        self.traffic_src_sess = session.Wan_Emulator(wanem, ssh_private_key=ssh_key)
                        assert_true(wanem_ip is not None, 'wanem_ip can not be None if src_type is wanem')
                        src_ip = wanem_ip
                        break
            elif src_type == 'sp':
                self.traffic_src_sess = ApplianceSession(src, ssh_private_key=ssh_key)
            if dst_type == 'tg':
                tgs_name = [dst]
                tgs = createSpecificTgInfos(tgs_name, 'full', ssh_private_key=ssh_key)
                self.traffic_dst_sess = tgs[0]['tgsess']
                if translated_dst_ip is None:
                    if dst_ip is None:
                        dst_ip = tgs[0]['datapath_ip']
                else:
                    dst_ip = translated_dst_ip
            elif dst_type == 'wanem':
                for wanem in wanems:
                    if dst in wanem['name']:
                        self.traffic_dst_sess = session.Wan_Emulator(wanem, ssh_private_key=ssh_key)
                        assert_true(wanem_ip is not None, 'wanem_ip can not be None if dst_type is wanem')
                        if translated_dst_ip is None:
                            if dst_ip is None:
                                dst_ip = wanem_ip
                        else:
                            dst_ip = translated_dst_ip
                        break
            elif dst_type == 'internet':
                tcp_ports = []
                udp_ports = []
                if translated_dst_ip is None:
                    dst_ip = internet_ip
                else:
                    dst_ip = translated_dst_ip
            elif dst_type == 'sp':
                self.traffic_dst_sess = ApplianceSession(dst, ssh_private_key=ssh_key)

        self.step.genStep("Sending Traffic, src: %s, dst: %s." % (src_ip, dst_ip))

        self.ping_output_file = "ping_result.txt"
        if ping:
            self.step.genInfo("Send ping traffic, src: %s, dst: %s." % (src_ip, dst_ip))
            self.traffic_src_sess.execute("rm -rf %s" % self.ping_output_file)
            ping_cmd = "ping"
            if ipv6_traffic:
                ping_cmd = "ping6"
            if ping_int is None:
                self.traffic_src_sess.execute(
                    "nohup %s %s | while read endlooop; do echo \"$(date): $endlooop\"; done > %s &" % (ping_cmd,
                                                                                                        dst_ip,
                                                                                                        self.ping_output_file))
            else:
                self.traffic_src_sess.execute(
                    "nohup %s -I %s %s > %s &" % (ping_cmd, ping_int, dst_ip, self.ping_output_file))
        elif ping_sp:
            self.step.genInfo("Send ping traffic, src: %s, dst: %s." % (src_ip, dst_ip))
            if (ping_int is None) and (seg is None):
                applianceCliToShell(self.traffic_src_sess)
                self.traffic_src_sess.execute("nohup ping %s &" % dst_ip)
                applianceShellToCli(self.traffic_src_sess)
            elif seg is None:
                applianceCliToShell(self.traffic_src_sess)
                self.traffic_src_sess.execute("nohup ping -I %s %s &" % (ping_int, dst_ip))
                applianceShellToCli(self.traffic_src_sess)
            elif use_only_seg:
                self.traffic_src_sess.execute("ping %s -seg %s" % (dst_ip, seg))
            else:
                self.traffic_src_sess.execute("ping -I %s %s -seg %s" % (ping_int, dst_ip, seg))

        result={'result_udp':[],'result_tcp':[]}
        if udp_ports:
            for i in range(len(udp_ports)):
                t = int(time.time())
                r = ['iperf_out_client_' + str(t), 'iperf_out_server_' + str(t)]
                port = udp_ports[i]
                if src_type == 'sp':
                    applianceCliToShell(self.traffic_src_sess)
                    self.step.genInfo("Send udp traffic, src: %s, dst: %s, port: %s." % (src_ip, dst_ip, port))
                    self.traffic_dst_sess.execute("nohup iperf -s -p {} -u  > {} 2>&1 &".format(port, r[1]))
                    time.sleep(1)
                    if bandwidth == None:
                        self.traffic_src_sess.execute("nohup iperf -c %s -p %s -u -t %s > %s  2>&1 &" % (
                            dst_ip, port, str(udp_traffic_duration), r[0]))
                    else:
                        self.traffic_src_sess.execute("nohup iperf -c %s -p %s -u -b %s -t %s > %s  2>&1 &" % (
                            dst_ip, port, bandwidth, str(udp_traffic_duration), r[0]))
                elif not translated_udp_ports:
                    self.step.genInfo("Send udp traffic, src: %s, dst: %s, port: %s." % (src_ip, dst_ip, port))
                    self.traffic_dst_sess.execute("nohup iperf -s -p {} -u  > {} 2>&1 &".format(port, r[1]))
                    time.sleep(1)
                    if bandwidth == None:
                        self.traffic_src_sess.execute("nohup iperf -c %s -p %s -u -t %s > %s  2>&1 &" % (
                        dst_ip, port, str(udp_traffic_duration), r[0]))
                    else:
                        self.traffic_src_sess.execute("nohup iperf -c %s -p %s -u -b %s -t %s > %s  2>&1 &" % (
                        dst_ip, port, bandwidth, str(udp_traffic_duration), r[0]))
                else:
                    translated_port = translated_udp_ports[i]
                    self.step.genInfo("Send udp traffic, src: %s, dst: %s, port: %s." % (src_ip, dst_ip, port))
                    self.traffic_dst_sess.execute("nohup iperf -s -p %s -u > %s 2>&1 &" % (translated_port, r[1]))
                    time.sleep(1)
                    if bandwidth == None:
                        self.traffic_src_sess.execute("nohup iperf -c %s -p %s -u -t %s > %s 2>&1 &" % (
                        dst_ip, port, str(udp_traffic_duration), r[0]))
                    else:
                        self.traffic_src_sess.execute("nohup iperf -c %s -p %s -u -b %s -t %s > %s 2>&1 &" % (
                        dst_ip, port, bandwidth, str(udp_traffic_duration), r[0]))
                time.sleep(5)
                if save_output == 'yes':
                    time.sleep(5)
                    self.traffic_src_sess.execute('rm -rf %s' % output_file_name)
                    self.traffic_src_sess.execute('cp %s %s' % (r[0], output_file_name))
                p = translated_port if translated_udp_ports else port
                result['result_udp'].append(
                    self.validate_iperf_traffic(self.traffic_src_sess, self.traffic_dst_sess, src_ip, dst_ip, r, p,
                                                'udp'))

        if tcp_ports:
            for i in range(len(tcp_ports)):
                t = int(time.time())
                r = ['iperf_out_client_' + str(t), 'iperf_out_server_' + str(t)]
                port = tcp_ports[i]
                if src_type == 'sp':
                    applianceCliToShell(self.traffic_src_sess)
                    self.step.genInfo("Send tcp traffic, src: %s, dst: %s, port: %s." % (src_ip, dst_ip, port))
                    self.traffic_dst_sess.execute("nohup iperf -s -p %s > %s 2>&1 &" % (port, r[1]))
                    time.sleep(1)
                    self.traffic_src_sess.execute(
                        "nohup iperf -c %s -p %s -t %s > %s 2>&1 &" % (
                            dst_ip, port, str(tcp_traffic_duration), r[0]))

                elif not translated_tcp_ports:
                    self.step.genInfo("Send tcp traffic, src: %s, dst: %s, port: %s." % (src_ip, dst_ip, port))
                    self.traffic_dst_sess.execute("nohup iperf -s -p %s > %s 2>&1 &" % (port, r[1]))
                    time.sleep(1)
                    self.traffic_src_sess.execute(
                        "nohup iperf -c %s -p %s -t %s > %s 2>&1 &" % (dst_ip, port, str(tcp_traffic_duration), r[0]))
                else:
                    translated_port = translated_tcp_ports[i]
                    self.step.genInfo("Send tcp traffic, src: %s, dst: %s, port: %s." % (src_ip, dst_ip, port))
                    self.traffic_dst_sess.execute("nohup iperf -s -p %s > %s 2>&1 &" % (translated_port, r[1]))
                    time.sleep(1)
                    self.traffic_src_sess.execute(
                        "nohup iperf -c %s -p %s -t %s > %s 2>&1 &" % (dst_ip, port, str(tcp_traffic_duration), r[0]))
                if save_output == 'yes':
                    time.sleep(5)
                    self.traffic_src_sess.execute('rm -rf %s' % output_file_name)
                    self.traffic_src_sess.execute('cp %s %s' % (r[0], output_file_name))
                p = translated_port if translated_tcp_ports else port
                result['result_tcp'].append(
                    self.validate_iperf_traffic(self.traffic_src_sess, self.traffic_dst_sess, src_ip, dst_ip, r, p))

        if tcp_ports or udp_ports:
            return result

        self.curl_output_file = "curl_output.txt"
        self.url = url
        if http:
            if http_int is None:
                self.traffic_src_sess.execute("nohup curl -v %s > %s 2>&1 &" % (url, self.curl_output_file))
            else:
                self.traffic_src_sess.execute("nohup curl -v --interface %s %s > %s 2>&1 &" % (http_int, url, self.curl_output_file))
        elif https:
            if http_int is None:
                for i in range(curl_count):
                    self.traffic_src_sess.execute("nohup curl -v -k %s > %s 2>&1 &" % (url, self.curl_output_file))
            else:
                for i in range(curl_count):
                    self.traffic_src_sess.execute("nohup curl -v -k --interface %s %s > %s 2>&1 &" % (http_int, url, self.curl_output_file))
        elif wget:
            self.wget_output_file = "wget_output.txt"
            cmd = "nohup wget %s > %s " % (url,self.wget_output_file)
            self.traffic_src_sess.execute("wget %s > %s" % (url,self.wget_output_file))

        time.sleep(5)


    def send_parallel_traffic(self, ssh_key=None, src=None, src_ip=None, src_type='tg', ping=False, ping_ips=[], ping_sp=False, ping_int=None, seg=None, use_only_seg=False, http=False, https=False, http_int=None, urls=[]):
        if src_type == 'tg':
            tgs_name = [src]
            tgs = createSpecificTgInfos(tgs_name, 'full', ssh_private_key=ssh_key)
            self.traffic_src_sess = tgs[0]['tgsess']
            if src_ip is None:
                src_ip = tgs[0]['datapath_ip']
        elif src_type == 'sp':
            src_ip = "Appliance"
            self.traffic_src_sess = ApplianceSession(src, ssh_private_key=ssh_key)

        if ping or ping_sp:
            assert len(ping_ips) > 0, "Please provide list of ping IPs"
            max_capacity = str(len(ping_ips))
            self.traffic_src_sess.execute("rm ping_ips.txt")
            self.traffic_src_sess.execute("touch ping_ips.txt")
            for ip in ping_ips:
                cmd = "echo " + ip + " >> ping_ips.txt"
                self.traffic_src_sess.execute(cmd)
            self.step.genInfo("Sending %s ping requests in parallel from src %s" % (max_capacity, src_ip))
            self.ping_output_file = "ping_result.txt"
            if ping:
                if ping_int is None:
                    self.traffic_src_sess.execute("nohup cat ping_ips.txt | xargs -P %s -n 1 ping > %s &" % (max_capacity, self.ping_output_file))
                else:
                    self.traffic_src_sess.execute("nohup cat ping_ips.txt | xargs -P %s -n 1 ping -I %s > %s &" % (max_capacity, ping_int, self.ping_output_file))
            elif ping_sp:
                if (ping_int is None) and (seg is None):
                    applianceCliToShell(self.traffic_src_sess)
                    self.traffic_src_sess.execute("nohup cat ping_ips.txt | xargs -P %s -n 1 ping > %s &" % (max_capacity, self.ping_output_file))
                    applianceShellToCli(self.traffic_src_sess)
                elif seg is None:
                    applianceCliToShell(self.traffic_src_sess)
                    self.traffic_src_sess.execute("nohup cat ping_ips.txt | xargs -P %s -n 1 ping -I %s > %s &" % (max_capacity, ping_int, self.ping_output_file))
                    applianceShellToCli(self.traffic_src_sess)
                elif use_only_seg:
                    self.traffic_src_sess.execute("nohup cat ping_ips.txt | xargs -P %s -n 1 ping -seg %s > %s " % (max_capacity, seg, self.ping_output_file))
                else:
                    self.traffic_src_sess.execute(
                        "nohup cat ping_ips.txt | xargs -P %s -n 1 ping -I %s -seg %s > %s" % (max_capacity, ping_int, seg, self.ping_output_file))

        if http or https:
            assert len(urls) > 0, "Please provide urls"
            max_capacity = str(len(urls))
            self.traffic_src_sess.execute("rm URLS.txt")
            self.traffic_src_sess.execute("touch URLS.txt")
            for url in urls:
                cmd = "echo " + url + " >> URLS.txt"
                self.traffic_src_sess.execute(cmd)
            self.step.genInfo("Sending %s http/s requests in parallel from src %s" % (max_capacity, src_ip))
            self.curl_output_file = "curl_output.txt"
            if http:
                if http_int is None:
                    self.traffic_src_sess.execute("nohup cat URLS.txt | xargs -P %s -n 1 curl -v > %s &" % (max_capacity, self.curl_output_file))
                else:
                    self.traffic_src_sess.execute(
                        "nohup cat URLS.txt | xargs -P %s -n 1 curl -v --interface %s > %s &" % (max_capacity, http_int, self.curl_output_file))
            elif https:
                if http_int is None:
                    self.traffic_src_sess.execute("nohup cat URLS.txt | xargs -P %s -n 1 curl -v -k > %s &" % (max_capacity, self.curl_output_file))
                else:
                    self.traffic_src_sess.execute(
                        "nohup  cat URLS.txt | xargs -P %s -n 1 curl -v -k --interface %s > %s &" % ( max_capacity, http_int, self.curl_output_file))

    def abortTraffic(self, only_source=False):
        """
        Abort all traffic
        """
        self.step.genStep("Aborting traffic")
        if only_source:
            self.traffic_src_sess.execute("kill -9 `ps -ef | grep -e ping -e iperf | grep -v color | awk '{print $2}'`")
        else:
            list(map(lambda x: x.execute("kill -9 `ps -ef | grep -e ping -e iperf | grep -v color | awk '{print $2}'`"),
                    [self.traffic_src_sess, self.traffic_dst_sess]))
        self.step.genInfo("Traffic aborted")

    def abortSpTraffic(self, src=None, dst=None, only_source=False, only_dest=False):
        """
        Abort all traffic for Ecorg Appliances
        src: sp deatils of source
        dst: sp details of destination
        Author: Anil Rao (5 Apr 2021)
        """
        self.step.genStep("Aborting SP traffic")
        if src is not None:
            self.traffic_src_sess = ApplianceSession(src)
        if dst is not None:
            self.traffic_dst_sess = ApplianceSession(dst)
        if only_source:
            applianceCliToShell(self.traffic_src_sess)
            self.traffic_src_sess.execute("kill -9 `ps -ef | grep -e ping -e iperf | grep -v color | awk '{print $2}'`")
            applianceShellToCli(self.traffic_src_sess)
        elif only_dest:
            applianceCliToShell(self.traffic_dst_sess)
            self.traffic_dst_sess.execute("kill -9 `ps -ef | grep -e ping -e iperf | grep -v color | awk '{print $2}'`")
            applianceShellToCli(self.traffic_dst_sess)
        else:
            applianceCliToShell(self.traffic_src_sess)
            applianceCliToShell(self.traffic_dst_sess)
            list(map(lambda x: x.execute("kill -9 `ps -ef | grep -e ping -e iperf | grep -v color | awk '{print $2}'`"),
                [self.traffic_src_sess, self.traffic_dst_sess]))
            applianceShellToCli(self.traffic_src_sess)
            applianceShellToCli(self.traffic_dst_sess)
        self.step.genInfo("Traffic aborted")

    def validate_iperf_traffic(self,src,dst,src_ip,dst_ip,file_name,port=5001,proto='tcp'):
        self.clear_buffer(src,dst)
        c=src.execute('cat {}'.format(file_name[0]))
        d=dst.execute('cat {}'.format(file_name[1]))
        logging.info("client iperf log:{}\n\n\nserver iperf log:{}".format(c,d))
#        if proto == 'tcp':
        r = re.search('local {} port[0-9 ]+connected with {} port {}'.format(src_ip, dst_ip, port), c)
#        elif proto == 'udp':
#        r=re.search('local {} port {} connected with {} port'.format(dst_ip,port,src_ip),d)
        if r == None:
            self.step.genStep("The client failed to connect server")
            return False
        self.step.genStep("Client:{} established connection with server:{} successully".format(src_ip,dst_ip))
        return True

    def clear_iperf_tg(self,*tg_list):
        [x['tgsess'].execute('killall iperf\nrm -f iperf_out*') for x in tg_list]

    def clear_buffer(self,*child):
        for s in child:
            try:
                s.sendline(' ')
                s.sendline('')
                time.sleep(4)
                s.read_nonblocking(1000000,2)
            except pexpect.TIMEOUT:
                pass
            finally:
                s.prompt(1)

    def validate_ping_traffic(self, ping_src_sess=None, connection_expected=True, packet_count_check=False, tolerance=0):
        self.step.genStep("validating ping response")
        if ping_src_sess is None:
            ping_src_sess = self.traffic_src_sess
        if packet_count_check:
            ping_src_sess.execute('killall -s SIGINT ping')
            output = ping_src_sess.execute('cat {}'.format(self.ping_output_file))
            if connection_expected:
                ping_stats = re.search(r'(\d+)\s+packets.*transmitted,\s+(\d+)\s+received,.*\s+(\d+.*)\%\s+packet\s+loss', output)
                self.step.genStep("Loss percentage is {}".format(ping_stats.group(3)))
                assert float(ping_stats.group(3)) <= tolerance, "ping not successful. Loss percentage is {}".format(
                    ping_stats.group(3))
            else:
                assert '64 bytes from ' not in output, "ping is successful which is not expected"
        else:
            ping_src_sess.execute('killall ping')
            output = ping_src_sess.execute('cat %s' % self.ping_output_file)
            if connection_expected:
                assert '64 bytes from ' in output or 'Destination Host Unreachable' in output, "ping not successful"
            else:
                assert '64 bytes from ' not in output, "ping is successful which is not expected"

    def validate_http_traffic(self, http_src_sess=None, check_connection=True, connection_expected=True, check_pattern=False, pattern=None, pattern_present=True):
        self.step.genStep("validating http/s response")
        if http_src_sess is None:
            http_src_sess = self.traffic_src_sess
        http_src_sess.execute('cat %s' % self.curl_output_file)
        output = http_src_sess.before
        http_src_sess.execute('killall curl')
        if check_connection:
            if connection_expected:
                assert 'Connected to ' in output, "curl could not connect to url %s" % self.url
            else:
                assert 'Connected to ' not in output, "curl connected to url %s which is not expected" % self.url

        if check_pattern:
            assert pattern is not None, "Please provide pattern to be checked"
            if pattern_present:
                assert pattern in output, "Expected pattern %s not found in curl result for url %s" % (pattern, self.url)
            else:
                assert pattern not in output, "Pattern %s found in curl result for url %s" % (pattern, self.url)
        self.step.genInfo("Http/s response validated")

    def getApplianceID(self, appliance_name):
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        for app in appliances:
            if app['hostName'].lower() == appliance_name.lower():
                return app['nePk']
        return None

    def checkalarm(self, sp=None, name=None, severity="WARNING", expected_alarm=1):
        self.step.genStep("Verifying Alarm")
        if sp is None:
            sp = self.sp
        assert name is not None, 'Alarm name can not be None'
        appliance_id = self.getApplianceID(sp['name'])
        alarms_detail = self.gmsrest.getApplianceAlarmById(appliance_id)
        alarm_count = 0
        for alarm in alarms_detail:
            self.step.genInfo(str(alarm))
            if (alarm['name'] == name) and (alarm['severity'] == severity):
                alarm_count += 1
        assert_equal(alarm_count, expected_alarm, "Expected number of alarms not found")
        self.step.genInfo("Alarm verified")

    def createBIO(self, BIOdetail=None):
        self.step.genStep("Creating overlays")
        if BIOdetail is None:
            BIOdetail = {'name': "Catchall",
                       'wanPorts': {"primary": ['1', '2'], "backup": []},
                       'boostTraffic': True,
                       'zoneId': 0,
                       'overlayFallbackOption': '1',
                       'internetPolicy': {"policyList": ["backhaul_via_overlay", "local_breakout"], "localBreakout": {"primary": ["2"], "backup": []}},
                       'match': {"overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.gmsrest.addOverlay(BIOdetail)
        self.step.genInfo("Overlays created")

    def applyBIO(self, BIO="Catchall", sps=None):
        """
        Apply overlays to appliances
        """
        self.step.genStep("Applying Overlay %s to Appliances" % BIO)
        if sps is None:
            sps = self.sps
        overlays = self.gmsrest.getOverlays()
        overlay_id = str([x for x in overlays if x['name'] == BIO][0]['id'])
        for sp in sps:
            appliance_id = str(self.getApplianceID(sp['name']))
            self.gmsrest.addApplyOverlays(nepk=appliance_id, overlayid=overlay_id)
        self.step.genInfo("Overlay applied to appliances")
        self.step.genInfo("Waiting for Overlay to get applied to appliances")
        time.sleep(60)
        self.step.genStep("Overlay %s applied to Appliances" % BIO)

    def removeBIO(self):
        self.step.genStep("Removing applied overlays from the appliances and deleting the overlay")
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()

    def check_packetloss(self, sps=None, expected_packet_loss=True, vrf_zone_mismatch=False, no_route=False, no_route_wan_pt=False, security_policy_drop=False, ipsec_rx_bad_sa=False, ZCI_warnings=False, LAN_rx_ttl_decrement=False):
        if sps is None:
            sps = self.sps
        self.step.genInfo("checking packet loss on each sp using tunbug")
        for sp in sps:
            result = self.spsession[sp['name']].execute("tunbug l3")
            if "No internal packet loss" in result:
                self.step.genInfo("No packet loss observed on %s" % sp['name'])
                packet_lost = False
            else:
                self.step.genInfo("Packet loss observed on %s" % sp['name'])
                packet_lost = True
                if vrf_zone_mismatch:
                    assert "Src zone/vrf mismatch" in result, "expected Src zone/vrf mismatch counter not observed"
                if no_route:
                    assert "no route (tx WAN)" in result, "expected no route (tx WAN) counter not observed"
                if no_route_wan_pt:
                    assert"no route (tx WAN PT)" in result, "expected no route (tx WAN PT) counter not observed"
                if security_policy_drop:
                    assert "Security policy drop" in result, "expected Security policy counter not observed"
                if ipsec_rx_bad_sa:
                    assert"IPsec rx bad sa" in result, "expected IPsec rx bad sa counter not observed"
                if ZCI_warnings:
                    assert "ZCI warnings" in result, "expected ZCI warnings counter not observed"
                if LAN_rx_ttl_decrement:
                    assert "LAN Rx TTL_1 b4 decrement" in result, "expected LAN Rx TTL_1 b4 decrement counter not observed"
            assert_equal(expected_packet_loss, packet_lost,
                         "packet loss status does not match with expected behaviour on %s" % sp['name'])                         
    
    def change_tunnel_state(self, sp=None, tunnel_alias=None, tunnel_id=None, state="up", thirdparty_tunnel=False):
        self.step.genStep("Changing tunnel state to admin %s" % state)
        if sp is None:
            sp = self.sps[0]
        if tunnel_id is None:
            assert tunnel_alias is not None, "tunnel_alias and id both can't be None"
            if thirdparty_tunnel:
                tunnels = applianceGetBySp(RestURL.THIRDPARTY_TUNNEL_ALIASES, sp)
            else:
                tunnels = applianceGetBySp(RestURL.TUNNEL_ALIASES, sp)
            for tun in tunnels:
                if tun['alias'] == tunnel_alias:
                    tunnel_id = tun['id']
                    break
        command = "interface tunnel " + str(tunnel_id) + " admin " + state
        self.spsession[sp['name']].execute(command)
        time.sleep(10) # waiting for tunnel state to change

    def get_tunnel_internal_name(self, sp=None, tunnel_alias=None):
        assert tunnel_alias is not None, "tunnel_alias can't be None"
        if sp is None:
            sp = self.sps[0]
        command = "show tunnel " + tunnel_alias
        tunnel_data = self.spsession[sp['name']].execute(command)
        lines = tunnel_data.splitlines()
        pattern = "Tunnel " + tunnel_alias
        for line in lines:
            if pattern in line:
                tunnel_int_name = line.split("(")[1].split(")")[0]
                break
        return tunnel_int_name

    def check_tunnel_status(self, sp=None, tunnel='all', tunnel_type='all', expected_admin_status='up', expected_oper_status='Up - Active'):
        if sp is None:
            sp = self.sps[0]
        self.step.genInfo("Verifying tunnel status for %s tunnel on %s" % (tunnel, sp['name']))
        if tunnel == "all":
            command = "show tunnel summary"
        else:
            tunnel_int_name = self.get_tunnel_internal_name(sp=sp, tunnel_alias=tunnel)
            command = "show tunnel " + tunnel_int_name

        app_sess = ApplianceSession(sp)
        tunnel_data = app_sess.execute(command)
        #tunnel_data = self.spsession[sp['name']].execute(command)
        lines = tunnel_data.splitlines()
        for line in lines:
            if tunnel == 'all':
                tunnel_data = line.split()
                if not tunnel_data or "show" in tunnel_data or "Admin" in tunnel_data or "-----" in tunnel_data:
                    continue
                match1 = re.search(r'\d+', tunnel_data[5])
                match2 = re.search(r'\d+', tunnel_data[6])
                if tunnel_data[3] == "-" and match1:
                    tunnel_oper_status = " ".join(tunnel_data[2:5])
                elif tunnel_data[3] == "-" and match2:
                    tunnel_oper_status = " ".join(tunnel_data[2:6])
                else:
                    tunnel_oper_status = tunnel_data[2]
                if tunnel_type == "all" or tunnel_type in line:
                    assert expected_admin_status in tunnel_data[1], "Admin status for tunnel %s is not as expected" % str(tunnel_data[0])
                    assert expected_oper_status in tunnel_oper_status, "Oper status for tunnel %s is not as expected"% str(tunnel_data[0])
            else:
                admin_status = re.findall(r'Admin:.*', line)
                if admin_status:
                    assert expected_admin_status in admin_status[0], "Admin status for tunnel is not as expected"
                    continue
                oper_status = re.findall(r'Oper:.*', line)
                if oper_status:
                    assert expected_oper_status in oper_status[0], "Oper status for tunnel is not as expected"
                    break



    #def createHAgroup(self, HAdetail=None, appliance1=None, appliance2=None, haint1="lan1", haint2="lan1", hasubnet="<redacted-ip>/24", mask=30, vlanstart=100, app1_lan_ha_ips=[], app1_wan_ha_ips=[], app1_wan_ha_nexthops=[], app2_lan_ha_ips=[], app2_wan_ha_ips=[], app2_wan_ha_nexthops=[], wan_bandwidth_app1=4000, wan_bandwidth_app2=4000):
    def createHAgroup(self, HAdetail=None, appliance1=None, appliance2=None, haint1="lan1", haint2="lan1",hasubnet=(lab_credentials.get('ip_2853') + "/24"), mask=30, vlanstart=100, app1_lan_ha_ips=[], app1_wan_ha_ips=[],app1_wan_ha_nexthops=[], app2_lan_ha_ips=[], app2_wan_ha_ips=[], app2_wan_ha_nexthops=[],wan_bandwidth_app1=4000, wan_bandwidth_app2=4000, syncintno='.164', localip=(lab_credentials.get('ip_2866')),peerip=(lab_credentials.get('ip_2867'))):
        self.step.genStep("Creating HA group")
        if appliance1 is None:
            appliance1 = self.sps[0]['name']
        if appliance2 is None:
            appliance2 = self.sps[1]['name']
        nepk1 = self.gmsrest.getAppliancesNepk(appliance1)
        nepk2 = self.gmsrest.getAppliancesNepk(appliance2)
        if HAdetail is None:
            HAdetail = {
                          "0": {
                            "appliances": [
                              {
                                "nePk": str(nepk1),
                                "haIf": haint1,
                                  "haSyncInfo": {"haSyncInterface": haint1+ syncintno, "localIP": localip,"peerIP": peerip}
                              },
                              {
                                "nePk": str(nepk2),
                                "haIf": haint2,
                                  "haSyncInfo": {"haSyncInterface": haint2 + syncintno, "localIP": peerip,"peerIP": localip}
                              }
                            ],
                            "subnet": hasubnet,
                            "mask": mask,
                            "vlanStart": vlanstart
                                }
                        }

        app1_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % str(nepk1))
        app2_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % str(nepk2))
        self.old_app1_deployment = copy.deepcopy(app1_deployment)
        self.old_app2_deployment = copy.deepcopy(app2_deployment)
        self.nepk1 = nepk1
        self.nepk2 = nepk2

        app1_deployment['sysConfig']['haIf'] = haint1
        app2_deployment['sysConfig']['haIf'] = haint2
        total_int_app1 = len(app1_deployment["modeIfs"])
        total_int_app2 = len(app2_deployment["modeIfs"])
        total_wan_int_app1 = 0
        total_wan_int_app2 = 0
        wan_labels_app1 = []
        wan_labels_app2 = []
        for intf in app1_deployment["modeIfs"]:
            if "wan" in intf["ifName"]:
                total_wan_int_app1 += 1
                wan_labels_app1.append(intf["applianceIPs"][0]["label"])
        for intf in app2_deployment["modeIfs"]:
            if "wan" in intf["ifName"]:
                total_wan_int_app2 += 1
                wan_labels_app2.append(intf["applianceIPs"][0]["label"])

        int_count = total_int_app1 + 1
        next_dev1 = "rtr" + str(int_count)
        for interface in app1_deployment["modeIfs"]:
            if interface["devNum"] == next_dev1:
                int_count += 1
                next_dev1 = "rtr" + str(int_count)
        next_dev2 = "rtr" + str(int_count + 1)


        if app1_wan_ha_ips == app1_lan_ha_ips == app2_wan_ha_ips == app2_lan_ha_ips == []:
            app1_wan_ha_nexthops = []
            app2_wan_ha_nexthops = []

            num_app2_wan = 1
            for i in range(total_wan_int_app1):
                wan_ip_app2 = "169.254.1." + str(num_app2_wan)
                wan_next_hop_app2 = "169.254.1." + str(num_app2_wan + 1)
                app2_wan_ha_ips.append(wan_ip_app2)
                app2_wan_ha_nexthops.append(wan_next_hop_app2)
                app1_lan_ha_ips.append(wan_next_hop_app2)
                num_app2_wan += 4

            num_app1_wan = num_app2_wan
            for i in range(total_wan_int_app2):
                wan_ip_app1 = "169.254.1."+ str(num_app1_wan)
                wan_next_hop_app1 = "169.254.1." + str(num_app1_wan + 1)
                app1_wan_ha_ips.append(wan_ip_app1)
                app1_wan_ha_nexthops.append(wan_next_hop_app1)
                app2_lan_ha_ips.append(wan_next_hop_app1)
                num_app1_wan += 4

        app_ips_app1_lan = []
        app_ips_app1_wan = []
        vlan_app1 = vlanstart

        for i in range(total_wan_int_app1):
            app_ips_app1_lan.append({"ip": app1_lan_ha_ips[i], "mask": mask, "wanNexthop": "", "dhcp": False, "lanSide": True, "wanSide": False, "label": "", "harden": 0, "behindNAT": "none", "maxBW": {}, "haif": True, "vlan": vlan_app1, "zone":0, "vrf":0})
            vlan_app1 += 1
        app1_deployment['modeIfs'].append({"devNum": next_dev1, "ifName": haint1, "side": "lan", "applianceIPs": app_ips_app1_lan})
        #self.step.genInfo(str(app1_deployment))
        for i in range(total_wan_int_app2):
            app_ips_app1_wan.append({"ip": app1_wan_ha_ips[i], "mask": mask, "wanNexthop": app1_wan_ha_nexthops[i], "dhcp": False,
             "lanSide": False, "wanSide": True, "label": wan_labels_app2[i], "harden": 0, "behindNAT": "none",
             "maxBW": {"inbound": wan_bandwidth_app2, "outbound": wan_bandwidth_app2}, "haif": True, "vlan": vlan_app1, "zone":0, "vrf":0})
            vlan_app1 += 1
        app1_deployment['modeIfs'].append({"devNum": next_dev2, "ifName": haint1, "side": "wan", "applianceIPs": app_ips_app1_wan})

        app_ips_app2_lan = []
        app_ips_app2_wan = []
        vlan_app2 = vlanstart

        int_count = total_int_app2 + 1
        next_dev1 = "rtr" + str(int_count)
        for interface in app2_deployment["modeIfs"]:
            if interface["devNum"] == next_dev1:
                int_count += 1
                next_dev1 = "rtr" + str(int_count)
        next_dev2 = "rtr" + str(int_count + 1)

        for i in range(total_wan_int_app1):
            app_ips_app2_wan.append({"ip": app2_wan_ha_ips[i], "mask": mask, "wanNexthop": app2_wan_ha_nexthops[i], "dhcp": False,
             "lanSide": False, "wanSide": True, "label": wan_labels_app1[i], "harden": 0, "behindNAT": "none",
             "maxBW": {"inbound": wan_bandwidth_app1, "outbound": wan_bandwidth_app1}, "haif": True, "vlan": vlan_app2, "zone":0, "vrf":0})
            vlan_app2 += 1
        app2_deployment['modeIfs'].append({"devNum": next_dev1, "ifName": haint1, "side": "wan", "applianceIPs": app_ips_app2_wan})

        for i in range(total_wan_int_app2):
            app_ips_app2_lan.append({"ip": app2_lan_ha_ips[i], "mask": mask, "wanNexthop": ("0.0.0.0"), "dhcp": False,
             "lanSide": True, "wanSide": False, "label": "", "harden": 0, "behindNAT": "none",
             "maxBW": {}, "haif": True, "vlan": vlan_app2,  "zone":0, "vrf":0})
            vlan_app2 += 1
        app2_deployment['modeIfs'].append({"devNum": next_dev2, "ifName": haint1, "side": "lan", "applianceIPs": app_ips_app2_lan})

        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % str(nepk1), app1_deployment)
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % str(nepk2), app2_deployment)
        postGmsRestSession(GmsRestURL.HAGROUPS, HAdetail)
        time.sleep(60)
        self.step.genInfo("HA group created")

    def deleteHAgroup(self):

        self.step.genStep("Deleting HA group")
        HAdetail = {
                    }
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % str(self.nepk1), self.old_app1_deployment)
        time.sleep(60)
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % str(self.nepk2), self.old_app2_deployment)
        time.sleep(60)
        postGmsRestSession(GmsRestURL.HAGROUPS, HAdetail)
        time.sleep(60)
        self.step.genInfo("HA group deleted")

    def add_route_map_cli(self, sp=None, mapname="map1", priority=10, match="any", tunnel=None, down_action="pass-through"):
        self.step.genStep("Creating route map with priority %s on appliance %s" % (priority, sp['name']))
        assert tunnel is not None, "tunnel name can't be None"
        if sp is None:
            sp = self.sps[0]
        tun_name = self. get_tunnel_internal_name(sp=sp, tunnel_alias=tunnel)
        command1 = 'route-map ' + mapname + ' ' + str(priority) + ' comment "Automation routemap"'
        command2 = 'route-map ' + mapname + ' ' + str(priority) + ' match matchstr ' + match
        command3 = 'route-map ' + mapname + ' ' + str(priority) + ' set tunnel ' + tun_name + ' if-down ' + down_action
        command4 = 'write mem'
        self.spsession[sp['name']].execute(command1)
        self.spsession[sp['name']].execute(command2)
        self.spsession[sp['name']].execute(command3)
        self.spsession[sp['name']].execute(command4)
        self.step.genInfo("route map created with priority %s on appliance %s" % (priority, sp['name']))

    def delete_route_map_cli(self, sp=None, mapname="map1", priority=10):
        self.step.genStep("Deleting route map with priority %s on appliance %s" % (priority, sp['name']))
        if sp is None:
            sp = self.sps[0]
        command1 = 'no route-map ' + mapname + ' ' + str(priority)
        command2 = 'write mem'
        self.spsession[sp['name']].execute(command1)
        self.spsession[sp['name']].execute(command2)
        self.step.genInfo("route map removed with priority %s on appliance %s" % (priority, sp['name']))

    def set_tg_interface_ip(self, tg=None, int=None, ip=None, mask=("255.255.255.0")):
        """
        Configure TG specific interface ip
        author:srath
        """
        self.step.genStep("Setting Ip address of tg %s for interface %s to %s %s" %(tg,int,ip,mask))
        assert tg is not None, "tg can' be None"
        assert int is not None, "int can' be None"
        assert ip is not None, "ip can' be None"
        tgs_name = [tg]
        tg_info = createSpecificTgInfos(tgs_name, 'full')[0]
        tg_sess = tg_info['tgsess']
        result = tg_sess.execute("ifconfig %s %s netmask %s" %(int,ip,mask))
        return result

    def add_tg_route(self, tg=None, target_host=None, target_network=None, mask=("255.255.255.0"), gw=None, dev=None, default_gw=False):
        """
        Add route in TG
        author:srath
        """
        self.step.genStep("Adding route in TG %s" % tg)
        assert tg is not None, "tg can' be None"
        assert dev is not None, "device can' be None"
        assert gw is not None, "gateway can' be None"

        if default_gw:
            cmd  = "route add default gw %s dev %s" %(gw, dev)
        elif target_host is not None:
            cmd  = "route add -host %s netmask %s gw %s dev %s" %(target_host,mask,gw,dev)
        elif target_network is not None:
            cmd = "route add -net %s netmask %s gw %s dev %s" % (target_network, mask, gw, dev)
        else:
            self.step.genInfo("Both target_host and target_network are None for specific route. so not configuring anything.")
            return None
        tgs_name = [tg]
        tg_info = createSpecificTgInfos(tgs_name, 'full')[0]
        tg_sess = tg_info['tgsess']
        self.step.genInfo(cmd)
        result = tg_sess.execute(cmd)
        tg_sess.close()
        return result

    def del_tg_route(self, tg=None, target_host=None, target_network=None, mask=("255.255.255.0"), gw=None, dev=None, default_gw=False):
        """
        Delete route in TG
        author:srath
        """
        self.step.genStep("Adding route in TG %s" % tg)
        assert tg is not None, "tg can' be None"
        assert dev is not None, "device can' be None"
        assert gw is not None, "gateway can' be None"

        if default_gw:
            cmd  = "route del default gw %s dev %s" %(gw, dev)
        elif target_host is not None:
            cmd  = "route del -host %s netmask %s gw %s dev %s" %(target_host,mask,gw,dev)
        elif target_network is not None:
            cmd = "route del -net %s netmask %s gw %s dev %s" % (target_network, mask, gw, dev)
        else:
            self.step.genInfo("Both target_host and target_network are None for specific route. so not deleting any route.")
            return None
        tgs_name = [tg]
        tg_info = createSpecificTgInfos(tgs_name, 'full')[0]
        tg_sess = tg_info['tgsess']
        self.step.genInfo(cmd)
        result = tg_sess.execute(cmd)
        tg_sess.close()
        return result

    def add_nameserver_tg(self, tg=None, nameserver=None):
        """
        Add nameserver entry in /etc/resolv.conf file of TG
        """
        tgs_name = [tg]
        tgs = createSpecificTgInfos(tgs_name, 'full')
        tg_sess = tgs[0]['tgsess']
        self.step.genInfo("Adding nameserver %s in resolv.conf" % nameserver)
        cmd = "sed -i '2 i nameserver %s' /etc/resolv.conf" % nameserver
        result = tg_sess.execute(cmd)
        return result

    def remove_redistribution_map(self, sps, rtmap="", mapType=""):
        json_data = applianceGetBySp("redistributionMaps?mapType=%s" % mapType, sps)
        if rtmap in json_data:
            del json_data[rtmap]
        self.step.genInfo(json_data)
        appliancePostBySp("redistributionMaps?mapType=%s" % mapType, json_data, sps)

    def remove_nameserver_tg(self, tg=None, nameserver=None):
        """
        Remove nameserver entry in /etc/resolv.conf file of TG
        """
        tgs_name = [tg]
        tgs = createSpecificTgInfos(tgs_name, 'full')
        tg_sess = tgs[0]['tgsess']
        self.step.genInfo("Removing nameserver %s in resolv.conf" % nameserver)
        cmd = "sed -i '/%s/d' /etc/resolv.conf" % nameserver
        result = tg_sess.execute(cmd)
        return result

    def get_zone_id_from_sp(self, sp, zone_name="Default"):
        '''
        This method is used to get zone ID of appliance zones
        author: Anil Rao
        '''
        all_zones = applianceGetBySp(RestURL.ALL_ZONES, sp)
        if zone_name == "Default":
            return "0"
        else:
            for zone_id, zone_data in list(all_zones.items()):
                if zone_name == zone_data["name"]:
                    return zone_id

    def addSecurityPolicy(self, sp, policy=None, src_zone="Default", dst_zone="Default", action="allow", acl="",
                          priority='20000', logging="disable", logging_priority="0", rule='enable'):
        '''
        This method is used for adding security policies between different zones of appliance
        author: Anil Rao
        '''
        self.step.genStep("Adding Security policy rule from zone %s to zone %s in %s" % (src_zone, dst_zone, sp['name']))
        if policy is None:
            src_zone_id = self.get_zone_id_from_sp(sp, zone_name=src_zone)
            dst_zone_id = self.get_zone_id_from_sp(sp, zone_name=dst_zone)
            from_to = str(src_zone_id) + "_" + str(dst_zone_id)
            policy_data = {
                "data": {
                    "map1": {
                        from_to: {
                            "prio": {
                                priority: {
                                    "match": {'acl': acl},
                                    "misc": {'rule': rule, 'logging': logging, 'logging_priority': logging_priority},
                                    "comment": "",
                                    "gms_marked": True,
                                    "set": {'action': action}
                                },
                                "65535": {
                                    "match": {},
                                    "misc": {'rule': 'enable', 'logging': 'disable', 'logging_priority': 0},
                                    "comment": "",
                                    "gms_marked": True,
                                    "set": {'action': 'deny'}
                                }
                            }
                        }
                    }
                },
                "options": {
                    "merge": False,
                    "templateApply": False
                }
            }
        appliancePostBySp(RestURL.SECURITY_MAPS, policy_data, sp)
        time.sleep(60)  # waiting for security policy setting to get reflected in appliance
        self.step.genInfo("Security policy rule added from zone %s to zone %s" % (src_zone, dst_zone))

    def addSecurityPolicy_GMS(self, sp, policy_data=None, src_zone="Default", dst_zone="Default", action="allow", acl="",
                          priority='10', logging="disable", logging_priority="0", rule='enable', match_json=None):
        '''
        This method is used for adding security policies between different zones of appliance
        author: Anil Rao
        '''
        self.step.genStep("Adding Security policy rule from zone %s to zone %s in %s" % (src_zone, dst_zone, sp['name']))
        app_id = self.getApplianceID(sp['name'])
        if match_json is None:
            match_json = {'acl': acl}
        if policy_data is None:
            src_zone_id = self.get_zone_id_from_sp(sp, zone_name=src_zone)
            dst_zone_id = self.get_zone_id_from_sp(sp, zone_name=dst_zone)
            from_to = str(src_zone_id) + "_" + str(dst_zone_id)
            policy_data = {
                "data": {
                    "map1": {
                        from_to: {
                            "prio": {
                                priority: {
                                    "match": match_json,
                                    "misc": {'rule': rule, 'logging': logging, 'logging_priority': logging_priority},
                                    "comment": "",
                                    "gms_marked": False,
                                    "set": {'action': action}
                                },
                                "65535": {
                                    "match": {},
                                    "misc": {'rule': 'enable', 'logging': 'disable', 'logging_priority': 0},
                                    "comment": "",
                                    "gms_marked": False,
                                    "set": {'action': 'deny'}
                                }
                            }
                        }
                    }
                },
                "options": {
                    "merge": False,
                    "templateApply": False
                }
            }

        mapsettings_data = {"map1": {"logging": {"imp_fw_drop": 2}}}
        postGmsRestSession(GmsRestURL.SECURITY_MAPS % app_id, policy_data)
        postGmsRestSession(GmsRestURL.SECURITY_MAP_SETTINGS % app_id, mapsettings_data)
        time.sleep(20)  # waiting for security policy setting to get reflected in appliance
        self.step.genInfo("Security policy rule added from zone %s to zone %s" % (src_zone, dst_zone))

    def deleteSecurityPolicy(self, sp, policy=None, src_zone="Default", dst_zone="Default", src_segment="Default", dst_segment="Default", action="allow", acl="", priority='20000', logging="disable", logging_priority="0", rule='enable'):
        self.step.genStep("Deleting Security policy rule from vrf %s zone %s to vrf %s zone %s" % (src_segment, src_zone, dst_segment, dst_zone))
        app_id = self.getApplianceID(sp['name'])
        if policy is None:
            src_zone_id = self.get_zone_id_from_sp(sp, zone_name=src_zone)
            dst_zone_id = self.get_zone_id_from_sp(sp, zone_name=dst_zone)
            from_to = str(src_zone_id) + "_" + str(dst_zone_id)
            policy_data = {
                          "data": {
                            "map1": {
                              from_to: {
                                "prio": {
                                  "65535": {
                                    "match": {"acl": ""},
                                    "misc": {'rule': 'enable', 'logging': 'disable', 'logging_priority': 0},
                                    "comment": "",
                                    "gms_marked": False,
                                    "set": {'action': 'deny'}
                                  }
                                }
                              }
                            }
                          },
                          "settings": {"map1": {"logging": {"imp_fw_drop": "2"}}},
                          "options": {"merge": False, "templateApply": False}
                        }
        else:
            if policy.lower() == 'default':
                policy_data = {"data": {"map1": {}}, "settings": {"map1": {"logging": {"imp_fw_drop": 2}}}, "options": {"merge": False, "templateApply": False}}
            else:
                policy_data = policy
        mapsettings_data = {"map1": {"logging": {"imp_fw_drop": 2}}}
        postGmsRestSession(GmsRestURL.SECURITY_MAPS % app_id, policy_data)
        postGmsRestSession(GmsRestURL.SECURITY_MAP_SETTINGS % app_id, mapsettings_data)
        time.sleep(20)  # waiting for security policy setting to get push to all appliances from orchestrator
        self.step.genInfo("Security policy rule deleted from vrf %s zone %s to vrf %s zone %s" % (src_segment, src_zone, dst_segment, dst_zone))

    def deleteSecurityPolicyMap(self, sp, map_name="map1"):
        self.step.genStep("Deleting Security policy map:  %s"%map_name)
        app_id = self.getApplianceID(sp['name'])
        deleteGmsRestSession(GmsRestURL.SECURITY_MAPS_DELETE % (app_id, map_name))
        mapsettings_data = {"map1": {"logging": {"imp_fw_drop": 2}}}
        postGmsRestSession(GmsRestURL.SECURITY_MAP_SETTINGS % app_id, mapsettings_data)
        time.sleep(20)  # waiting for security policy setting to get push to all appliances from orchestrator
        self.step.genInfo("Security policy map: %s deleted" % map_name)

    def deleteLoopback(self, sp=None, interfaces=[]):
        '''
        This definition is used to delete list of loopback interfaces on sp
        :param sp: sp on which loopback needs to be deleted
        :param interfaces: list of loopback interfaces to be deleted
        Author: Anil Rao (April 25 2021)
        '''
        flag = 1
        self.step.genStep("Deleting Loopback interfaces")
        assert sp is not None, "sp can't be None"
        assert len(interfaces) != 0, "loopback interface list can't be None"
        loopback_data = applianceGetBySp(RestURL.LOOPBACK, sp)
        for interface in interfaces:
            if interface not in loopback_data:
                self.step.genInfo("loopback interface {} not present in sp".format(interface))
                flag = 0
                break
        assert flag == 1, "loopback interface {} not present in sp".format(interface)
        for interface in interfaces:
            tail_url = RestURL.LOOPBACK + "/" + interface
            applianceRestDeleteBySp(tail_url, sp)
        self.step.genInfo("Loopback interface added for all SPs")

    def create_label(self, type="wan", name=None, active=True, topology=0):
        self.step.genStep("Creating label %s." % name)
        labels = getGmsRestSession(GmsRestURL.GMS_INTERFACELABELS)
        label_ids =[]
        for label_type, label_details in list(labels.items()):
            for label_id, detail in list(label_details.items()):
                label_ids.append(label_id)
        available_labels=[]
        curr_max_label_id = sorted(map(int,label_ids))[-1]
        next_label_id = int(curr_max_label_id) + 1
        for label_type, label_details in list(labels.items()):
            if label_type == type:
                for label_id, detail in list(label_details.items()):
                                              
                    if detail['name'] == name:
                        if detail['active'] == active:
                            self.step.genInfo("Label already exists and in active State %s. No Changes required" % active)
                            available_labels.append(name)
                        elif detail['active'] == False:
                            self.step.genInfo('Label already exists and State different. Changing active State')
                            labels[type][label_id] = {"name": name, "topology": topology, "active": active}
                            postGmsRestSession(GmsRestURL.GMS_INTERFACELABELS, labels)
                            available_labels.append(name)
                    else:
                        continue
        logger.info(available_labels)
        if name not in available_labels:
            labels[type][next_label_id] = {"name": name, "topology": topology, "active": active}
            postGmsRestSession(GmsRestURL.GMS_INTERFACELABELS, labels)
            time.sleep(60)  # waiting for labels to get pushed to appliances
            self.step.genInfo("Label %s created." % name)
        else:
            self.step.genInfo("Label already exists and in active State No Changes required")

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

    def get_label_ids(self, labels=None):
        '''
        This method is used to get the label ids for label names
        :param labels: list of label names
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

    def verify_passthrough_tunnels_status(self, appliance_name='all', limit="30", matchingAlias="Passthrough", tunnel_name="all", expected_status="Up - Active", exclude_tunnel=None, loop=12, interval=20):
        self.step.genStep("Verifying Passthrough tunnels status")
        iter = 0
        while iter <= loop:
            iter += 1
            passthrough_tunnels = getGmsRestSession(GmsRestURL.PASSTHROUGH_TUNNELS % (limit, matchingAlias))
            self.step.genInfo(str(passthrough_tunnels))
            if len(passthrough_tunnels) == 0:
                self.step.genInfo("Looping.. Expected passthrough tunnels are not visible yet.")
                time.sleep(interval)
                continue
            else:
                break
        assert len(passthrough_tunnels) > 0, "No Passthrough tunnel exists with alias name %s" % matchingAlias
        iter = 0
        while iter <= loop:
            iter += 1
            loop_flag = False
            passthrough_tunnels = getGmsRestSession(GmsRestURL.PASSTHROUGH_TUNNELS % (limit, matchingAlias))
            self.step.genInfo(str(passthrough_tunnels))
            if appliance_name != "all":
                app_id = self.getApplianceID(appliance_name)
                for app,tunnel_data in list(passthrough_tunnels.items()):
                    if app == str(app_id):
                        for tun_id, tun_details in list(tunnel_data.items()):
                            if tunnel_name != "all":
                                if tun_details['alias'] == tunnel_name:
                                    if tun_details['operStatus'] != expected_status:
                                        self.step.genInfo("Tunnel %s status is %s and not as expected(%s) yet" % (tun_details['alias'], tun_details['operStatus'], expected_status))
                                        loop_flag = True
                                        break
                            else:
                                if exclude_tunnel is not None and tun_details['alias'] != exclude_tunnel:
                                    if tun_details['operStatus'] != expected_status:
                                        self.step.genInfo("Tunnel %s status is %s and not as expected(%s)" % (tun_details['alias'], tun_details['operStatus'], expected_status))
                                        loop_flag = True
            else:
                for app, tunnel_data in list(passthrough_tunnels.items()):
                    for tun_id, tun_details in list(tunnel_data.items()):
                        if tunnel_name != "all":
                            if tun_details['alias'] == tunnel_name:
                                if tun_details['operStatus'] != expected_status:
                                    self.step.genInfo("Tunnel %s status is %s and not as expected(%s)" % (tun_details['alias'], tun_details['operStatus'], expected_status))
                                    loop_flag = True
                                    break
                        else:
                            if exclude_tunnel is not None and tun_details['alias'] != exclude_tunnel:
                                if tun_details['operStatus'] != expected_status:
                                    self.step.genInfo("Tunnel %s status is %s and not as expected(%s)" % (tun_details['alias'], tun_details['operStatus'], expected_status))
                                    loop_flag = True
                                    break
            if loop_flag:
                time.sleep(interval)
                self.step.genInfo("Looping.. Waiting for tunnel to be in expected state")
                continue
            else:
                break
        assert loop_flag is False, "one or more tunnels are not found to be in expected state"
        self.step.genInfo("Passthrough tunnels status verified")

    def change_app_int_status(self, sp=None, intf=None, status="up"):
        if sp is None:
            sp = self.sps[0]
        assert intf is not None, "Please mention the interface name"
        if status == "up":
            self.step.genInfo('Bringing up interface %s of appliance %s' % (intf, sp['name']))
            command = 'no interface %s shutdown' % intf
        elif status == "down":
            self.step.genInfo('Shutting down interface %s of appliance %s' % (intf, sp['name']))
            command = 'interface %s shutdown' % intf
        self.spsession[sp['name']].execute(command)

    def createDelayLoss(self, session=None, enable_delay=False, enable_loss=False, enable_delayloss=False,
                        delay="0", loss="0", interfaces=None, using_tc=True, using_kwanem=False):
        # Please note that thsi method will not work on appliance. will only work for wan emulator or any linux machine like TG
        # if you are using kwanem, do below steps before using it
        # these steps need to be done manually on wanem before adding delay
        # step1- execute the command:  insmod /tools/lib/kwanem.ko (copy kwanem.co from any other wanem to /tools/lib)
        # step2 - execute the command : cp /proc/kwanem/config /root/config
        self.step.genStep('Add delay or loss to the wanem interfaces')
        if session is None:
            session = self.wanem_session
        if interfaces is None:
            interfaces = self.delayloss_int
        if using_kwanem:
            result = session.execute("cat /proc/kwanem/config_adapters")
            if "No such file or directory" in result:
                session.execute("insmod /tools/lib/kwanem.ko")
                session.execute("yes | cp /proc/kwanem/config /root/config")
                res = session.execute("cat /proc/kwanem/config_adapters")
                assert_true("Adapter Configuration" in res)
            if enable_delay and not enable_loss:
                loss = "0"
            if enable_loss and not enable_delay :
                delay = "0"
            cmd1 = 'echo -e "'
            for int in interfaces:
                cmd1 = cmd1 + int + ' 155000 155000 ' + str(delay) + ' ' + str(loss) + '\n'
            cmd1 = cmd1 + '" > /root/config'
            cmd2 = 'cat /root/config > /proc/kwanem/config'
            cmd3 = 'cat /proc/kwanem/config_adapters'
            session.execute(cmd1)
            session.execute(cmd2)
            session.execute(cmd3) # this is to display delay loss values
        elif using_tc:
            for int in interfaces:
                if enable_delay:
                    cmd = 'tc qdisc change dev ' + int + ' root netem delay ' + str(delay) + 'ms'
                    session.execute(cmd)
                if enable_loss:
                    cmd = 'tc qdisc change dev ' + int + ' root netem loss ' + str(loss) + '%'
                    session.execute(cmd)
                if enable_delayloss:
                    cmd = 'tc qdisc add dev ' + int + ' root netem delay ' + str(delay) + 'ms' + ' loss ' + str(loss) + '%'
                    output = session.execute(cmd)
                    #self.step.genInfo(output)
                    if output == "Error: Exclusivity flag on, cannot modify.":
                        cmd = 'tc qdisc change dev ' + int + ' root netem delay ' + str(delay) + 'ms' + ' loss ' + str(loss) + '%'
                        session.execute(cmd)
                        self.step.genInfo("Configured Loss & Latency")
                        output = session.execute("tc qdisc show")
                        self.step.genInfo(output)

    def get_tunnel_endpoints(self, sp=None, tunnel=None):
        self.step.genStep("Fetching tunnel endpoints for tunnel %s" % tunnel)
        if sp is None:
            sp = self.sps[0]
        tunnel_int_name = self.get_tunnel_internal_name(sp=sp, tunnel_alias=tunnel)
        command = "show tunnel " + tunnel_int_name
        tunnel_data = self.spsession[sp['name']].execute(command)
        lines = tunnel_data.splitlines()
        for line in lines:
            if "Local IP address" in line:
                local_endpoint = line.split(":")[1].strip()
            if "Remote IP address" in line:
                remote_endpoint = line.split(":")[1].strip()
        self.step.genInfo("Tunnel endpoints for tunnel %s are %s %s" % (tunnel, local_endpoint, remote_endpoint))
        return (local_endpoint, remote_endpoint)

    def capture_packet(self, appliance_name=None, interface='mgmt0', protocol=None, port=None, verbose=False, file="auto_output.pcap", capture_time=None, capture_packets=None, via_shell=False):
        self.step.genStep("Starting packet capture in the appliance %s" % appliance_name)
        if appliance_name is None:
            appliance_name= self.sp1['name']
        assert interface is not None, "Please mention the interface for packet capture"
        cmd = "tcpdump -i " + interface
        if protocol is not None:
            cmd = cmd + " " + protocol
        if port is not None:
            cmd = cmd = cmd + " port " + str(port)
        if verbose:
            cmd = cmd + " -vv"
        if capture_packets is not None:
            cmd = cmd + " -c " + str(capture_packets)
        if via_shell:
            file = "/var/opt/tms/tcpdumps/" + file
        cmd = cmd + " -w " + file
        stop_cmd = '\003'
        self.step.genInfo("Packet capture started")
        for sp in self.sps:
            if sp['name'] == appliance_name:
                tcpdump_session = ApplianceSession(sp)
                break
        self.tcpdump_spsession = tcpdump_session
        if via_shell:
            applianceCliToShell(tcpdump_session)
        self.tcpdump_spsession.execute(cmd)
        if capture_time is not None:
            time.sleep(int(capture_time))
            tcpdump_session.execute(stop_cmd)
            if via_shell:
                applianceShellToCli(tcpdump_session)
            self.step.genInfo("Packet capture stopped after %s seconds" % str(capture_time))
        self.via_shell = via_shell
        return tcpdump_session

    def stop_capture_packet(self, tcpdump_session=None):
        self.step.genStep("Stopping packet capture which was started by capture_packet method")
        via_shell = self.via_shell
        stop_cmd = '\003'
        time.sleep(10)
        if tcpdump_session is None:
            tcpdump_session = self.tcpdump_spsession
        tcpdump_session.execute(stop_cmd)
        if via_shell:
            applianceShellToCli(tcpdump_session)
        self.step.genInfo("Packet capture stopped")

    def find_pattern_captured_tcpdump(self, appliance_name=None, pattern=None, pattern_present=True, file="auto_output.pcap", via_shell=True, path="/var/opt/tms/tcpdumps/"):
        self.step.genStep("Verifying pattern %s in captured packets in the appliance %s" % (pattern, appliance_name))
        if appliance_name is None:
            appliance_name = self.sp1['name']
        cmd = "tcpdump -r " + file
        spsession = self.spsession[appliance_name]
        if via_shell:
            cmd = "tcpdump -r " + path + file
            applianceCliToShell(spsession)
        resp = spsession.execute(cmd)
        self.step.genInfo("Output of tcpdump capture:" + str(resp))
        if via_shell:
            applianceShellToCli(spsession)
        if pattern_present:
            if pattern in resp:
                self.step.genInfo("Pattern verified in captured packets")
                return True
            else:
                self.step.genInfo("Pattern not found in packet capture")
                return False
        else:
            if pattern in resp:
                self.step.genInfo("Pattern found in packet capture which is not expected")
                return False
            else:
                self.step.genInfo("Pattern verified in captured packets")
                return True

    def find_pattern_captured_tshark(self, tg_name=None, ssh_key=None, pattern=None, pattern_present=True, protocol=None, file="auto_output.pcap", move_file=False):
        "tshark must be installed on TG for this method"
        if pattern_present:
            self.step.genStep("Verifying that pattern %s is present in captured packets" % pattern)
        else:
            self.step.genStep("Verifying that pattern %s is not present in captured packets" % pattern)
        tgs = createSpecificTgInfos(tg_name, 'full', ssh_private_key=ssh_key)
        tg_sess = tgs[0]['tgsess']
        cmd = "tshark -r " + file
        if protocol is not None:
            cmd = cmd + " -O " + protocol
        resp = tg_sess.execute(cmd)
        if pattern_present:
            assert pattern in resp, "Pattern not found in packet capture"
        else:
            assert_false(pattern in resp, "Pattern found in packet capture which is not expected")
        self.step.genInfo("Pattern verified in captured packets")

    def move_file_from_app_to_tg(self, tg_name=None, app_ip=None, app_username='admin', app_passwd=None, filename="auto_output.pcap", location_on_app="/var/opt/tms/tcpdumps", ssh_key=None):
        if app_passwd is None:
            app_passwd = lab_credentials.get('lab_password')
        tgs = createSpecificTgInfos(tg_name, 'full', ssh_private_key=ssh_key)
        tg_sess = tgs[0]['tgsess']
        cmd = "sshpass -p " + app_passwd + " scp " + app_username + "@" + app_ip + ":" + location_on_app + "/" + filename + " ."
        tg_sess.execute(cmd)
        time.sleep(20) # waiting for scp to get completed

    def reboot_appliances(self, appliances='all', emptydb=False, wait_time=180):
        self.step.genStep("Rebooting %s appliances" % str(appliances))
        if appliances == 'all':
            spsessions = self.allspsessions
        else:
            spsessions = []
            for app in appliances:
                spsessions.append(self.spsession[app])
        for sess in spsessions:
            if not emptydb:
                sess.execute_async("reboot")
            else:
                sess.execute_async("reboot empty-db")
        self.step.genInfo("Waiting %s sec for appliances to reboot" % str(wait_time))
        time.sleep(wait_time)
        self.allspsessions = []
        self.spsession = {}
        for sp in self.sps:
            app_sess = ApplianceSession(sp)
            self.allspsessions.append(app_sess)
            self.spsession[sp['name']] = app_sess
        self.spsessions = self.allspsessions

    def send_selfgen_internet_traffic(self, appliance_name=None, int="mgmt0", dst_ip=None, dst_domain=None, https=True, via_shell=True):
        if appliance_name is None:
            appliance_name = self.sp1['name']
        spsession = self.spsession[appliance_name]
        if dst_ip:
            dst = dst_ip
        elif dst_domain:
            dst = dst_domain
        if https:
            cmd = "curl -k --interface " + int + " https://" + dst
        else:
            cmd = "curl --interface " + int + " http://" + dst
        if via_shell:
            applianceCliToShell(spsession)
        resp = spsession.execute(cmd)
        if via_shell:
            applianceShellToCli(spsession)

    def create_static_route(self, sp, vrf=None, subnet="", nhop=("0.0.0.0"), interface="default", metric="50",
                            dir="ANY", zone_id=0, gms_marked=False, comment=None, via_cli=False):
        if comment is None:
            comment = "\"\""
        self.step.genInfo("Configure static route for prefix %s in vrf %s on appliance %s with nexthop=%s, interface=%s, "
                          "metric=%s, dir=%s, comment=%s"% (subnet, vrf, sp['name'], nhop, interface, metric, dir, comment))

        if not via_cli:
            if vrf is None:
                rest_url = RestURL.SUBNETS3_CONFIGURED
            else:
                vrf_id = self.get_segment_id(segment=vrf)
                rest_url = RestURL.SUBNETS3_CONFIGURED + "/vrfs/" + str(vrf_id)
            logging.info(rest_url)
            existing_configured_subnets = applianceGetBySp(rest_url, sp)
            import pprint
            pprint.pprint(existing_configured_subnets)
            if "prefix" not in existing_configured_subnets:
                existing_configured_subnets = {}
                existing_configured_subnets["prefix"] = {}
            json_data = {
                subnet: {
                    "nhop": {
                        nhop: {
                            "interface": {
                                interface: {
                                    "comment": comment,
                                    "metric": metric,
                                    "dir": dir,
                                    "gms_marked": gms_marked,
                                    "zone_id": zone_id
                                }
                            }
                        }
                    }
                }
            }
            existing_configured_subnets['prefix'].update(json_data)
            json_data = existing_configured_subnets
            appliancePostBySp(rest_url, json_data, sp)
        else:
            for i in range(len(self.sspsessions)):
                if self.sspsessions[i].hostname == sp['name']:
                    spsession = self.sspsessions[i]
                    break
            if vrf is None:
                segment = ""
            else:
                segment = "segment" + vrf
            spsession.execute("subnet %s %s nexthop %s interface %s metric %s"
                                        % (subnet, segment, nhop, interface, metric))
            spsession.execute("subnet %s %s nexthop %s interface %s comment %s"
                                        % (subnet, segment, nhop, interface, comment))
            spsession.execute("subnet %s %s nexthop %s interface %s dir %s"
                                        % (subnet, segment, nhop, interface, dir))

    def config_vr(self, vrsess, cmd_list=""):
        list(map(lambda x: vrsess.execute(x), cmd_list))

    def delete_static_routes(self, sp, vrf=None):
        self.step.genStep("Delete static routes")
        if vrf:
            vrf_id = self.get_segment_id(segment=vrf)
            rest_url = RestURL.SUBNETS3_CONFIGURED + "/vrfs/" + str(vrf_id)
        else:
            rest_url = RestURL.SUBNETS3_CONFIGURED
        json_data = {}
        appliancePostBySp(rest_url, json_data, sp)

    def delete_acls(self,sps):                 
        for sp in sps:
            url = "acls/"
            acls = applianceGetBySp(url, sp)
            for key, val in list(acls.items()):
                url = "acls/" + key
                self.step.genInfo("Delete Acl in aplliances")
                applianceRestDeleteBySp(url, sp)

    def configureBoostLicenseUnderDeployment(self, sps=None, boost=10000, boost_flag=True, boost_plus_flag=True):
        self.step.genStep("Under deployment page configure boost on appliances")
        if sps is None:
            sps = self.sps
        for sp in sps:
            deployment_rest = applianceGetBySp(RestURL.DEPLOYMENT, sp)
            deployment_rest['sysConfig']['license']['ecBoostBW'] = boost
            deployment_rest['sysConfig']['license']['ecBoost'] = boost_flag
            deployment_rest['sysConfig']['license']['ecPlus'] = boost_plus_flag
            appliancePostBySp(RestURL.DEPLOYMENT, deployment_rest, sp)

    def set_appliance_location(self,contact_name="",contact_email="",address="",city="",country="",state="",zipcode=""):
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        for app in appliances:
            nepk = app['nePk']
            #data = {"overlaySettings":{"ipsecUdpPort":"12000","isUserDefinedIPSecUDPPort":false},"contact":{"name":"","email":""},"location":{"address":"","address2":"","city":"","country":"","state":"","zipCode":""}}
            data = {"overlaySettings":{"ipsecUdpPort":"12000","isUserDefinedIPSecUDPPort":False},"contact":{"name":contact_name,"email":contact_email},"location":{"address":address,"address2":"","city":city,"country":country,"state":state,"zipCode":zipcode}}
            postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % nepk, data)

    def set_label(self, data={}):
        if data == {}:
            data={"wan":{"1":{"name":"MPLS","active":'true',"topology":0}, "2":{"name":"Internet","active":'true',"topology":0},
                         "3":{"name":"LTE","active":'true',"topology":0}, "6":{"name":"MPLS1","active":'true',"topology":0},
                         "7":{"name":"INET1","active":'true',"topology":0}, "8":{"name":"MPLS2","active":'true',"topology":0},
                         "9":{"name":"INET2","active":'true',"topology":0}},
                  "lan":{"4":{"name":"Voice","active":'true',"topology":0}, "5":{"name":"Data","active":'true',"topology":0}}}
        postGmsRestSession(GmsRestURL.GMS_INTERFACELABELS, data)

    def add_redistribution_map(self, sp, map_name, map_type="subshare-out", prio="10", src_proto="local", match_ospf_tag=None,
                               match_ospf_rtype=None, match_comm_flt=None, match_bgp_community=None, set_metric=None, action="permit",
                               set_bgp_lcl_pref=None, set_bgp_med=None, set_nhop_addr=None, set_bgp_asn_prepend_cnt=None, set_ospf_tag=None,
                               match_prefix=None, set_bgp_community=None, set_bgp_comm_action="append", rule_comment=None):
        """
        :param sp: self.sps[0],self.sps[1]...
        :param map_name:
        :param map_type: subshare-out, ospf-out, bgp-inbound, bgp-outbound
        :param prio:
        :param src_proto: local, bgp, ospf
        :param match_prefix
        :param match_ospf_tag:
        :param match_ospf_rtype:
        :param match_comm_flt:
        :param match_bgp_community:
        :param set_ospf_tag:
        :param set_bgp_community:
        :param set_metric:
        :param action:
        :param set_bgp_lcl_pref:
        :param set_bgp_med:
        :param set_nhop_addr:
        :param set_bgp_asn_prepend_cnt:
        :param set_bgp_comm_action:
        :param rule_comment:
        :return:
        """

        if map_type == "subshare-out":
            cur_data = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT, sp)
        elif map_type == "ospf-out":
            cur_data = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_OSPF_OUT, sp)
        elif map_type == "bgp-outbound":
            cur_data = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, sp)
        elif map_type == "bgp-inbound":
            cur_data = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_IN, sp)
        else:
            self.step.genInfo(" Please check map type!!!")
            assert_true(map_type, "subshare-out")

        self.step.genInfo("Route map before update: %s" % cur_data)

        rule_data = {"enabled": True, "gms_marked": False, "match": {}, "set": {}}
        rule_data["match"]["src_proto"] = src_proto
        if match_prefix is not None:
            rule_data["match"]["prefix"] = match_prefix
        if match_ospf_tag is not None:
            rule_data["match"]["ospf_tag"] = match_ospf_tag
        if match_ospf_rtype is not None:
            rule_data["match"]["ospf_rtype"] = match_ospf_rtype
        if match_comm_flt is not None:
            rule_data["match"]["comm_flt"] = match_comm_flt
        if match_bgp_community is not None:
            rule_data["match"]["bgp_community"] = match_bgp_community
        if set_metric is not None:
            rule_data["set"]["metric"] = set_metric
        if action is not None:
            rule_data["set"]["action"] = action
        if set_bgp_lcl_pref is not None:
            rule_data["set"]["bgp_cl_pref"] = set_bgp_lcl_pref
        if set_bgp_med is not None:
            rule_data["set"]["bgp_med"] = set_bgp_med
        if set_nhop_addr is not None:
            rule_data["set"]["nhop_addr"] = set_nhop_addr
        if set_bgp_asn_prepend_cnt is not None:
            rule_data["set"]["bgp_asn_prepend_cnt"] = set_bgp_asn_prepend_cnt
        if set_ospf_tag is not None:
            rule_data["set"]["ospf_tag"] = set_ospf_tag
        if set_bgp_comm_action.lower() == 'remove':
            if self.beyond9200:
                rule_data["set"]["bgp_comm_action"] = set_bgp_comm_action
        if set_bgp_community is not None and set_bgp_comm_action.lower() != 'remove':
            rule_data["set"]["bgp_community"] = set_bgp_community
            if self.beyond9200:
                rule_data["set"]["bgp_comm_action"] = set_bgp_comm_action
        if rule_comment is not None:
            rule_data["set"]["comment"] = rule_comment

        # cur_data.update(rtmap_data)
        if map_name not in cur_data:
            cur_data[map_name] = {}
            cur_data[map_name]["self"] = map_name
            cur_data[map_name]["map_type"] = map_type
            cur_data[map_name]["prio"] = {}
        cur_data[map_name]['prio'][prio] = rule_data
        self.step.genInfo("Route map after update:%s" % cur_data)

        if map_type == "subshare-out":
            data_after_post = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT, cur_data, sp)
        elif map_type == "ospf-out":
            data_after_post = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_OSPF_OUT, cur_data, sp)
        elif map_type == "bgp-outbound":
            self.configBGPrm = True
            data_after_post = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, cur_data, sp)
        elif map_type == "bgp-inbound":
            self.configBGPrm = True
            data_after_post = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_IN, cur_data, sp)
        else:
            self.step.genInfo("Please check map type!!!")
        self.step.genInfo("Message received after post:%s" % data_after_post)
