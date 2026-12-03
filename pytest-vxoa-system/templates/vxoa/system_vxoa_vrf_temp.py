from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_temp import SystemVxoaTemp
from api.common.http_exceptions import EnhancedHTTPException
import copy
import re
import time

class SystemVxoaVRFTemp(SystemVxoaTemp, FlowsHelpers):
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
    def vrf_init(self):
        self.base_init()
        self.dep_vrfs = self.drive_data['dep_vrfs']
        self.loopbackvrf = self.drive_data['loopbacks'][3]
        self.base_vrfs = ["Default", "Default", "Default", "Default", "Default","Default","Default","Default","Default","Default"]
        self.base_zones = ["Default", "Default", "Default", "Default", "Default","Default","Default","Default","Default","Default"]

    def enable_vrf(self):
        self.step.genStep("Enabling VRF")
        vrf_data = {"enable": True}
        postGmsRestSession(GmsRestURL.VRF_ENABLE, vrf_data)
        self.step.genInfo("Waiting for VRF settings to get pushed to all appliances")
        time.sleep(90) # waiting for vrf setting to get push to all appliances from orchestrator
        self.step.genInfo("VRF Enabled")

    def disable_vrf(self):
        self.step.genStep("Disabling VRF")
        vrf_data = {"enable": False}
        postGmsRestSession(GmsRestURL.VRF_ENABLE, vrf_data)
        self.step.genInfo("Waiting for VRF settings to get pushed to all appliances")
        time.sleep(90)  # waiting for vrf setting to get push to all appliances from orchestrator
        self.step.genInfo("VRF Disabled")

    def add_segments(self, segments=None):
        self.step.genStep("Adding VRF segments")
        vrf_enabled = getGmsRestSession(GmsRestURL.VRF_ENABLE)
        if vrf_enabled['enable'] is False:
            self.enable_vrf()  # you should not add segments without enabling vrf
        existing_segments = self.get_segments(detail=False)
        if len(existing_segments) > 1:
            self.delete_segments()
        if segments is None:
            segments = self.all_segments
        for seg in segments:
            segment_data = {"name": seg}
            self.step.genInfo("Adding segment %s" % seg)
            postGmsRestSession(GmsRestURL.VRF_SEGMENTS, segment_data)
            self.step.genInfo("Waiting for VRF settings to get pushed to all appliances")
            time.sleep(90)  # waiting for vrf setting to get push to all appliances from orchestrator
        self.step.genInfo("All VRF segments added")

    def get_segments(self, detail=True):
        self.step.genInfo("Fetching existing segments ")
        segments = getGmsRestSession(GmsRestURL.VRF_SEGMENTS)
        if detail is True:
            return list(segments.values())
        else:  # Return only segment ids
            return list(segments.keys())

    def get_segment_id(self, segment='Default'):
        segments = self.get_segments(detail=True)
        for seg in segments:
            if seg['name'] == segment:
                return seg['id']

    def get_zone_id_vrf(self, segment_name="Default", zone_name="Default"):
        self.step.genInfo("Fetching vrf related zone ids")
        segment_id = self.get_segment_id(segment=segment_name)
        vrf_zone_map = getGmsRestSession(GmsRestURL.VRF_ZONES_MAP)
        for vrf_id, zone_data in list(vrf_zone_map.items()):
            if vrf_id == str(segment_id):
                zones = list(zone_data.values())
                for zone in zones:
                    if zone['name'] == zone_name:
                        return zone['id']

    def delete_segments(self, seg_id="all", del_default=False):
        self.step.genStep("Deleting existing VRF segments")
        self.step.genInfo("Resetting VRFs for all interfaces to Default before deleting segments")
        for sp in self.sps:
            self.update_deployment_profile_vrf(sp, only_vrf_update=True, vrfs=self.base_vrfs, zones=self.base_zones)
        if seg_id == "all":
            segments = self.get_segments(detail=False)
            if del_default is False:  # this is for not deleting default segment
                for seg in segments:
                    if seg != "0":
                        tail_url = GmsRestURL.VRF_SEGMENTS + "?id=" + seg
                        deleteGmsRestSession(tail_url)
            else:
                for seg in segments:
                    tail_url = GmsRestURL.VRF_SEGMENTS + "?id=" + seg
                    deleteGmsRestSession(tail_url)
        else:
            tail_url = GmsRestURL.VRF_SEGMENTS + "?id=" + str(seg_id)
            deleteGmsRestSession(tail_url)
        self.step.genInfo("Waiting for VRF settings to get pushed to all appliances")
        time.sleep(90)  # waiting for vrf setting to get push to all appliances from orchestrator
        self.step.genInfo("Existing VRF segments deleted")

    def enableSubnetSharing_vrf(self, sps=None, vrf='all'):
        self.step.genStep("Enabling Subnet sharing for vrfs in all SPs")
        if sps is None:
            sps = self.sps
        if vrf == "all":
            vrf_ids = self.get_segments(detail=False)
            for vrf_id in vrf_ids:
                subnet_data = {"auto_subnet": {"vrf":
                    {vrf_id:
                        {"add_local_lan": True, "add_local_wan": True, "rtmap_to_subshare": "default_rtmap_to_subsh"}}}}
                list(map(lambda x: appliancePostBySp(RestURL.SYSTEM, subnet_data, x), sps))
        else:
            segments = self.get_segments()
            for segment in segments:
                if segment["name"] == vrf:
                    vrf_id = segment["id"]
                    break
            subnet_data = {"auto_subnet": {"vrf":
                    {vrf_id:
                        {"add_local_lan": True, "add_local_wan": True, "rtmap_to_subshare": "default_rtmap_to_subsh"}}}}
            list(map(lambda x: appliancePostBySp(RestURL.SYSTEM, subnet_data, x), sps))
        self.step.genInfo("Subnet sharing enabled for all SPs")

    def enable_e2e_zbf(self, enable=True):
        self.step.genStep("Enable/Disable End to end zone based firewall")
        zone_e2e_data = {"enable" : enable}
        postGmsRestSession(GmsRestURL.ZONES_EE_ENABLE, zone_e2e_data)
        self.step.genInfo("Waiting for zone settings to get pushed to all appliances")
        time.sleep(60)  # waiting for zone setting to get push to all appliances from orchestrator
        if enable:
            self.step.genInfo("End to end zone based firewall enabled")
        else:
            self.step.genInfo("End to end zone based firewall disabled")

    def update_deployment_profile_vrf(self, sp=None, only_vrf_update=False, all_update=True, label_update=False, fwmode_update=False, zone_update=False, ip_update=False, nexthop_update=False, interfaces=None, labels=None, fwmodes=None, vrfs=None, zones=None, ips=None, mask=None, next_hops=None, sub_int_update=False, sub_interfaces=None, add_vlan_id=False, vlan_update=False):
        '''
        Sample sub_interfaces argument value.
        sub_interfaces = [
                        {"phy_interface" : "wan0",
                         "vrf" : "Red",
                         "label" : "MPLS1",
                         "fwmode" : "Allow All",
                         "zone" : "Default",
                         "vlan" : 1},
                         {"phy_interface" : "wan1",
                         "vrf" : "Red",
                         "label" : "INET1",
                         "fwmode" : "Allow All",
                         "zone" : "zone1",
                         "vlan" : 1}
                         ]
        '''
        self.step.genInfo("Updating Deployment profile with vrf for %s" % str(sp['name']))
        if vrfs is None:
            vrfs = self.dep_vrfs
        if zones is None:
            zones = self.dep_zones
        zone_ids = [self.get_zone_id_vrf(segment_name=vrfs[i], zone_name=zones[i]) for i in range(len(vrfs))]
        if sub_int_update:
            for sub_int in sub_interfaces:
                sub_zone_id = self.get_zone_id_vrf(segment_name=sub_int["vrf"], zone_name=sub_int["zone"])
                sub_int["zone"] = sub_zone_id
        if only_vrf_update:
            self.update_deployment_profile(sp=sp, all_update=False, vrf_update=True, label_update=False, fwmode_update=False, zone_update=True,
                                                   interfaces=interfaces, labels=labels, fwmodes=fwmodes, vrfs=vrfs, zones=zone_ids,
                                                   sub_int_update=sub_int_update, sub_interfaces=sub_interfaces, add_vlan_id=add_vlan_id,
                                                   vlan_update=vlan_update)
        else:
            self.update_deployment_profile(sp=sp, all_update=all_update, vrf_update=True, label_update=label_update, fwmode_update=fwmode_update, zone_update=zone_update,
                                                   ip_update=ip_update, nexthop_update=nexthop_update, interfaces=interfaces, labels=labels, fwmodes=fwmodes, vrfs=vrfs, zones=zone_ids, ips=ips, mask=mask, next_hops=next_hops,
                                                   sub_int_update=sub_int_update, sub_interfaces=sub_interfaces, add_vlan_id=add_vlan_id,
                                                   vlan_update=vlan_update)

    def addloopback_vrf(self, sps=None, interface=None, ip=None, mask=None, label=None, zone=None, vrf=None, multiple=False, loopback_data=None):
        if vrf is None:
            vrf = self.loopbackvrf
        self.step.genInfo("Adding Loopback interface with vrf")
        '''
        loopback_data should be given in this format if multiple is True
        loopback_data = {
            interface1: {
                "admin": 'true',
                "ipaddr": ip,
                "nmask": mask, # should be an integer
                "label": label_name,
                "zone": zone_name,
                "vrf_id": vrf_name},
            interface2: {
                "admin": 'true',
                "ipaddr": ip,
                "nmask": mask, # should be an integer
                "label": label_name,
                "zone": zone_name,
                "vrf_id": vrf_name}
        }
        '''
        if multiple:
            assert loopback_data is not None, "Loopback data can't be None if multiple option is True"
            for int_name, int_data in list(loopback_data.items()):
                zone_id = self.get_zone_id_vrf(segment_name=int_data['vrf_id'], zone_name=int_data['zone'])
                vrf_id = self.get_segment_id(segment=int_data['vrf_id'])
                int_data['zone'] = zone_id
                int_data['vrf_id'] = vrf_id

        else:
            zone_id = self.get_zone_id_vrf(segment_name=vrf, zone_name=zone)
            vrf_id = self.get_segment_id(segment=vrf)
        self.addloopback(sps=sps, interface=interface, ip=ip, mask=mask, label=label, zone=zone_id, vrf=vrf_id, add_vrf=True, multiple=multiple, loopback_data=loopback_data)

    def createBIO_vrf(self, BIOdetail=None):
        self.step.genStep("Creating overlays")
        if BIOdetail is None:
            BIOdetail = {'name': "Catchall",
                       'wanPorts': {"primary": ['1', '2'], "backup": []},
                       'boostTraffic': True,
                       'overlayFallbackOption': '1',
                       'internetPolicy': {"policyList": ["backhaul_via_overlay", "local_breakout"], "localBreakout": {"primary": ["2"], "backup": []}},
                       'match': {"overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.gmsrest.addOverlay(BIOdetail)
        self.step.genInfo("Overlays created")

    def addIntersegment_DNAT(self, src_segment="", dst_segment="", dst_ip="", trans_dst_ip="", acl="", priority="20000", enable=True):
        self.step.genStep("Adding InterVrf DNAT rule from %s to %s" % (src_segment, dst_segment))
        src_seg_id = self.get_segment_id(segment=src_segment)
        dst_seg_id = str(self.get_segment_id(segment=dst_segment))
        dnat_data = {
                      priority: {
                        "match": {
                          "acl": acl,
                          "matchstr": {
                            "dst_ip": dst_ip
                          }
                        },
                        "set": {
                          "dst_vrf": dst_seg_id,
                          "trans_dst_ip": trans_dst_ip
                        },
                        "comment": "",
                        "enable": enable,
                        "gms_marked": True,
                        "misc": ""
                      }
                    }
        tail_url = GmsRestURL.VRF_DNAT % str(src_seg_id)
        try:
            dnatrules = getGmsRestSession(tail_url)
            dnatrules.update(dnat_data)
        except EnhancedHTTPException:
            #will hit if it doesn't have any exsisting rules
            dnatrules = dnat_data
        #postGmsRestSession(tail_url, dnat_data)
        postGmsRestSession(tail_url, dnatrules)
        self.step.genInfo("Waiting for DNAT settings to get pushed to all appliances")
        time.sleep(60)  # waiting for DNAT setting to get push to all appliances from orchestrator
        self.step.genInfo("InterVrf DNAT rule added from %s to %s" % (src_segment,dst_segment))

    def deleteIntersegment_DNAT(self, segment=""):
        self.step.genStep("Deleting all InterVrf DNAT rules for segment %s" % segment)
        seg_id = self.get_segment_id(segment=segment)
        deleteGmsRestSession(GmsRestURL.VRF_DNAT % str(seg_id))
        self.step.genInfo("Waiting for DNAT settings to get pushed to all appliances")
        time.sleep(60)  # waiting for DNAT setting to get push to all appliances from orchestrator
        self.step.genInfo("All InterVrf DNAT rules deleted for segment %s" % segment)

    def enableIntersegment_SNAT(self, src_segment="", dst_segment=""):
        self.step.genStep("Enabling InterVrf SNAT rule from %s to %s" % (src_segment, dst_segment))
        src_seg_id = self.get_segment_id(segment=src_segment)
        dst_seg_id = self.get_segment_id(segment=dst_segment)
        srctodst = str(src_seg_id) + "_" + str(dst_seg_id)
        snat_data = {
                srctodst: {"enable": True}
                    }
        postGmsRestSession(GmsRestURL.VRF_SNAT, snat_data)
        self.step.genInfo("Waiting for SNAT settings to get pushed to all appliances")
        time.sleep(60)  # waiting for SNAT setting to get push to all appliances from orchestrator
        self.step.genInfo("InterVrf SNAT rule enabled from %s to %s" % (src_segment, dst_segment))

    def disableIntersegment_SNAT(self, src_segment="", dst_segment=""):
        self.step.genStep("Disabling InterVrf SNAT rule from %s to %s" % (src_segment, dst_segment))
        src_seg_id = self.get_segment_id(segment=src_segment)
        dst_seg_id = self.get_segment_id(segment=dst_segment)
        srctodst = str(src_seg_id) + "_" + str(dst_seg_id)
        snat_data = {
                srctodst: {"enable": False}
                    }
        postGmsRestSession(GmsRestURL.VRF_SNAT, snat_data)
        self.step.genInfo("Waiting for SNAT settings to get pushed to all appliances")
        time.sleep(60)  # waiting for SNAT setting to get push to all appliances from orchestrator
        self.step.genInfo("InterVrf SNAT rule disabled from %s to %s" % (src_segment, dst_segment))

    def addSecurityPolicy_vrf(self, policy=None, src_zone="Default", dst_zone="Default", src_segment="Default", dst_segment="Default", action="allow", acl="", priority='20000', logging="disable", logging_priority="0", rule='enable'):
        self.step.genStep("Adding Security policy rule from vrf %s zone %s to vrf %s zone %s" % (src_segment, src_zone, dst_segment, dst_zone))
        if policy is None:
            src_zone_id = self. get_zone_id_vrf(segment_name=src_segment, zone_name=src_zone)
            dst_zone_id = self.get_zone_id_vrf(segment_name=dst_segment, zone_name=dst_zone)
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
                          "settings": {
                            "map1": {
                              "logging": {
                                "imp_fw_drop": "2"
                              }
                            }
                          },
                          "options": {
                            "merge": False,
                            "templateApply": False
                          }
                        }
        src_seg_id = self.get_segment_id(segment=src_segment)
        dst_seg_id = self.get_segment_id(segment=dst_segment)
        map = str(src_seg_id) + "_" + str(dst_seg_id)
        tail_url = GmsRestURL.VRF_SECURITY_POLICY_MAP % map
        postGmsRestSession(tail_url, policy_data)
        time.sleep(60)  # waiting for security policy setting to get push to all appliances from orchestrator
        self.step.genInfo("Security policy rule added from vrf %s zone %s to vrf %s zone %s" % (src_segment, src_zone, dst_segment, dst_zone))

    def add_interface(self,iface, ip, rtr_id='rtr99',spa =None, lan_wan_side="lan", wanNexthop=None, update_dep = {}):
        """
        :param spa:
        :param iface: interface name, lan1, lan2, blan0 ....
        :param ip:
        :param rtr_id:
        :param :lan_wan_side: create interface to lan or wan. default is lan.
        :param update_dep:{
        vrf:
        zone:
        label:
        fwmode:
        }
        :return:
        """
        if not spa:
            spa = self.sps[0]
        self.step.genStep("Add interface")
        dep_data = applianceGetBySp(RestURL.DEPLOYMENT, spa)
        logging.info("Dep data %s" % dep_data)
        for dep_ifaces in dep_data["modeIfs"]:  # dep_data["modeIfs"] is a list of dict, lan0/lan1/wan0
            if lan_wan_side in dep_ifaces["ifName"]:
                dep_data["modeIfs"].append(copy.deepcopy(dep_ifaces))
                dep_data["modeIfs"][-1]["devNum"] = rtr_id
                dep_data["modeIfs"][-1]["ifName"] = iface
                dep_data["modeIfs"][-1]["applianceIPs"][0]["ip"] = ip
                if wanNexthop:
                    dep_data["modeIfs"][-1]["applianceIPs"][0]["wanNexthop"] = wanNexthop
                if lan_wan_side == 'wan':
                    dep_data["modeIfs"][-1]['applianceIPs'][0]['wanSide'] = True
                    dep_data["modeIfs"][-1]['applianceIPs'][0]['lanSide'] = False
                else:
                    dep_data["modeIfs"][-1]['applianceIPs'][0]['wanSide'] = False
                    dep_data["modeIfs"][-1]['applianceIPs'][0]['lanSide'] = True
                logging.info("Dep data going to post %s" % dep_data)
                #post data
                appliancePostBySp(RestURL.DEPLOYMENT, dep_data, spa)
                logging.info("Added %s interface" % iface)
                break
        else:
            logging.warning("Unable to find lan interface %s" % iface)
        if update_dep:
            self.update_deployment_profile_vrf(spa, label_update=True, interfaces=[iface], vrfs=[update_dep['vrf']],
                                       zones=[update_dep['zone']], labels = [update_dep['label']])

    def del_interface(self, spa, iface):
        """

        :param spa:
        :param iface:
        :return:
        """
        self.step.genStep("Delete interface %s"%iface)
        dep_data = applianceGetBySp(RestURL.DEPLOYMENT, spa)
        logging.info("Dep data %s" % dep_data)
        for dep_ifaces in dep_data["modeIfs"]:  # dep_data["modeIfs"] is a list of dict, lan0/lan1/wan0
            if iface == dep_ifaces["ifName"]:
                dep_data["modeIfs"].pop(dep_data["modeIfs"].index(dep_ifaces))
                logging.info("Dep data going to post %s" % dep_data)
                #post data
                appliancePostBySp(RestURL.DEPLOYMENT, dep_data, spa)
                logging.info("Deleted %s interface" % iface)
                break
        else:
            logging.warning("Unable to find lan interface %s" % iface)


    def del_sub_interface(self,spa, iface, ip, vlan=None):
        '''

        :param spa:
        :param iface:
        :param ip:
        :param vlan:
        :return:
        '''
        self.step.genStep("Delete sub interface")
        if vlan:
            vlan = int(vlan)
        dep_data = applianceGetBySp(RestURL.DEPLOYMENT, spa)
        flag = False
        for dep_ifaces in dep_data["modeIfs"]:  # dep_data["modeIfs"] is a list of dict, lan0/lan1/wan0
            if iface == dep_ifaces["ifName"]:
                for sub_iface in dep_ifaces["applianceIPs"]:
                    if sub_iface['ip'] == ip and sub_iface.get("vlan") == vlan:
                        dep_ifaces["applianceIPs"].pop(dep_ifaces["applianceIPs"].index(sub_iface))
                        logging.info("Going to delete the iface %s subinterface %s ip and vlan %s" % (iface,ip, str(vlan)))
                        logging.info("Deployment data to post %s" % dep_data)
                        appliancePostBySp(RestURL.DEPLOYMENT, dep_data, spa)
                        flag = True
                        break
                else:
                    logging.warning("Unable to find the sub interface ip :%s and vlan %s" % (ip,str(vlan)))
        return flag

    def add_sub_interface(self,spa, iface, ip, vlan=None, mask=None, wanNexthop=None, update_dep={}, zone_update=False):
        '''

        :param spa:
        :param iface: interface name as a string eg. "lan0"
        :param ip:
        :param vlan: string value
        :param mask: integer value
        :param update_dep:{
        vrf:
        zone:
        label:
        fwmode:
        }
        :return:

        Enhancement : Added to pass mask as value in argument
        Enhancement Author: Anil Rao (19th April 2021)
        '''
        self.step.genStep("Add sub interface")
        dep_data = applianceGetBySp(RestURL.DEPLOYMENT, spa)
        for dep_ifaces in dep_data["modeIfs"]:  # dep_data["modeIfs"] is a list of dict, lan0/lan1/wan0
            if iface == dep_ifaces["ifName"]:
                dep_ifaces["applianceIPs"].append(dep_ifaces["applianceIPs"][0].copy())
                logging.info("ip.............%s......%s"%(ip,dep_ifaces["applianceIPs"][-1]["ip"]))
                dep_ifaces["applianceIPs"][-1]["ip"] = ip
                if vlan:
                    dep_ifaces["applianceIPs"][-1]["vlan"] = vlan
                if mask is not None:
                    dep_ifaces["applianceIPs"][-1]["mask"] = mask
                if wanNexthop is not None:
                    dep_ifaces["applianceIPs"][-1]["wanNexthop"] = wanNexthop
                logging.info("Deployment data to post %s"%dep_data)
                appliancePostBySp(RestURL.DEPLOYMENT,dep_data, spa)
                logging.info("Added sub iface %s with ip %s" % (iface,ip))
                if update_dep:
                    if zone_update:
                        update_dep['phy_interface'] = iface
                        self.update_deployment_profile_vrf(spa, sub_int_update=True, sub_interfaces=[update_dep],zone_update=True)
                        logging.info("Updated Deploymentfor sub iface %s with ip %s" % (iface, ip))
                        break
                    else:
                        update_dep['phy_interface'] = iface
                        self.update_deployment_profile_vrf(spa, sub_int_update=True,sub_interfaces=[update_dep])
                        logging.info("Updated Deploymentfor sub iface %s with ip %s" % (iface, ip))
                        break
        else:
            logging.warning("Unable to find the interface %s"%iface)

    def verify_deployment_params(self, verify_data):
        """
        :param verify_data:
        {
            "appliance":
            "lan0" :[{
                "vrf": "seg_name",
                "zone": "<fwz_name>",
                "label":"<data/voice>",
                "ip": "<redacted-ip>"   ---lan0 might have multiple ifaces, To diff b/w lan0's vlan or subiface without vlan or actual lan0.
                "fwmode": AllowAll/Harden/Stateful/StatefulSNAT
                },
                { one more might be a VLAN
                }
                ],
            "lan1": {
                "vrf":""
                }
        }
                :return:
                """
        self.step.genStep("Verify deployment parameters")
        sp = verify_data.pop("appliance")
        dep_data = applianceGetBySp(RestURL.DEPLOYMENT, sp)
        for iface, params in list(verify_data.items()): #lan0/wan0/lan1, params is a list
            for sub_iface in params: # lan0.1/lan0:10 in lan0
                flag = False
                for dep_ifaces in dep_data["modeIfs"]:   # dep_data["modeIfs"] is a list of dict, lan0/lan1/wan0
                    if iface==dep_ifaces["ifName"]:
                        for dep_iface_details in dep_ifaces["applianceIPs"]:  #for sub ifaces in lan0
                            if dep_iface_details["ip"] == sub_iface["ip"]:
                                if "vrf" in sub_iface:
                                    logging.info("Going to verify VRF %s for iface: %s and %s" % (sub_iface["vrf"], iface, sub_iface["ip"]))
                                    assert_equal(dep_iface_details["vrf"], self.get_segment_id(sub_iface["vrf"]), "Unable to find %s VRF in iface %s"%(sub_iface["vrf"],iface))
                                if "zone" in sub_iface:
                                    logging.info("Going to verify ZONE %s for iface: %s and %s" % (sub_iface["zone"], iface, sub_iface["ip"]))
                                    assert_equal(dep_iface_details["zone"], self.get_zone_id_vrf(sub_iface['vrf'],sub_iface["zone"]), "Unable to find %s Zone in iface %s"%(sub_iface["zone"],iface))
                                if "label" in sub_iface:
                                    logging.info("Going to verify LABEL %s for iface: %s and %s" % (sub_iface["label"],iface, sub_iface["ip"]))
                                    label_id = False
                                    label_key = iface[:-1]  #lan/wan/blan
                                    if label_key == "blan":
                                        label_key = "lan"
                                    iface_labels = dep_data["sysConfig"]["ifLabels"][label_key]
                                    for ids in iface_labels:
                                        if ids["name"] == sub_iface["label"]:
                                            label_id = ids["id"]
                                    assert_not_equal(label_id, False, "Invalid lable %s"%sub_iface["label"])
                                    assert_equal(dep_iface_details["label"], label_id, "Unable to find %s lable in iface %s"%(sub_iface["label"],iface))
                                if "vlan" in sub_iface:
                                    logging.info("Going to verify VLAN %s for iface: %s and %s" % (
                                    sub_iface["vlan"], iface, sub_iface["ip"]))
                                    assert_equal(dep_iface_details["vlan"], int(sub_iface["vlan"]), "Unable to find %s VLAN in iface %s"%(sub_iface["vlan"],iface))
                                if "fwmode" in sub_iface:
                                    fwmode_ids = {"AllowAll": 0,
                                                  "Harden": 1,
                                                  "Stateful": 2,
                                                  "StatefulSNAT": 3}
                                    logging.info("Going to verify FWmode %s for iface: %s and %s" % (
                                        sub_iface["fwmode"], iface, sub_iface["ip"]))
                                    assert_equal(dep_iface_details["harden"], fwmode_ids[sub_iface["fwmode"]],
                                                 "Unable to find %s fwmode in iface %s" % (sub_iface["fwmode"], iface))
                                logging.info("verified for iface: %s and %s"%(iface, sub_iface["ip"]))
                                flag = True
                                break
            assert_true(flag, "Unable to find the iface %s in deployment page, ip : %s"%(iface,sub_iface["ip"]))

    def updateVrfLoopback(self, sp=None, interface=None, ip=None, mask=None, label=None, vrf=None, zone=None):
        '''
        This definition is used to update loopback interface on sp
        :param sp: sp on which loopback needs to be updated
        :param interface: loopback interface to be updated
        :param ip:
        :param mask:
        :param label:
        :param vrf:
        :param zone:
        Author: Anil Rao (April 25 2021)
        '''
        flag = 1
        self.step.genStep("Updating Loopback interface")
        assert sp is not None, "sp can't be None"
        assert interface is not None, "loopback interface can't be None"
        assert vrf is not None, "vrf can't be None when updating loopback vrf"
        assert zone is not None, "zone can't be None when updating loopback vrf"
        loopback_data = applianceGetBySp(RestURL.LOOPBACK, sp)
        if interface not in loopback_data:
            self.step.genInfo("loopback interface {} not present in sp".format(interface))
            flag = 0
        assert flag == 1, "loopback interface {} not present in sp".format(interface)
        tail_url = RestURL.LOOPBACK + "/" + interface
        loopback_data = applianceGetBySp(tail_url, sp)
        if ip is not None:
            loopback_data.update({"ipaddr": ip})
        if mask is not None:
            loopback_data.update({"nmask": mask})
        if label is not None:
            loopback_data.update({"label": label})
        zone_id = self.get_zone_id_vrf(segment_name=vrf, zone_name=zone)
        vrf_id = self.get_segment_id(segment=vrf)
        loopback_data.update({"vrf_id": vrf_id, "zone": zone_id})
        appliancePostBySp(tail_url, loopback_data, sp)
        self.step.genInfo("Loopback interface updated successfully")

    def enable_subnet_sharing_per_vrf(self, sps=None, vrf='Default', add_local_lan=True, add_local_wan=True, add_local_asn=False,
                                      add_local_communities=False, local_communities=False, rtmap_to_subsh='default_rtmap_to_subsh',
                                      add_local_metric=0, local_asn_filter=False):
        sp_names = [sp['name'] for sp in sps]
        self.step.genInfo("Enabling subnet sharing for vrf %s on appliance(s) %s" % (vrf, sp_names))
        if sps is None:
            sps = self.sps
        segments = self.get_segments()
        for segment in segments:
            logging.info(segment)
            if segment["name"] == vrf:
                vrf_id = segment["id"]
                break
        subnet_data = {"auto_subnet": {"vrf":
                       {vrf_id:
                        {"add_local_lan": add_local_lan, "add_local_wan": add_local_wan, "rtmap_to_subshare": rtmap_to_subsh,
                         "add_local_metric": add_local_metric}}}}
        list(map(lambda x: appliancePostBySp(RestURL.SYSTEM, subnet_data, x), sps))
        self.step.genInfo("Subnet sharing enabled for vrf %s on appliance(s) %s" %(vrf, sp_names))
