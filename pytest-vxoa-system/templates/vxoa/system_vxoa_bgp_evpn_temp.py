import lab_credentials
from testsuites.system.common.system_helpers import FlowsHelpers, DhcpHelpers
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *
import ipaddress
import re
import clearpass_helper
import os
import sys
from collections import Counter

class SystemVxoaBGPEVPN(SystemVxoaVRFTemp,FlowsHelpers,DhcpHelpers):
    """
    Testbed is SQA-AUTO9
    Steps of this template:
    1)login VRs
    2)
    3)teardown
    author: cchao
    """

    def init(self):
        self.loopback_pool_subnet = (lab_credentials.get('ip_1090') + "/24")
        self.loopback_inf_id = "20000"
        self.all_segments = ['emp', 'mkt', 'sales', 'eng', 'acc']
        self.zones = ["emp_Green", "mkt_Blue", "sales_Yellow", "eng_Red"]
        self.serverIP = (lab_credentials.get('ip_2186'))
        self.rd_0 = [["1001", "1002"], ["1011", "1012"], ["1021", "1022"]]
        self.rd_1 = [["2001", "2002"], ["2011", "2012"], ["2021", "2022"]]
        self.rd_2 = [["3001", "3002"], ["3011", "3012"], ["3021", "3022"]]
        self.rd_3 = [["4001", "4002"], ["4011", "4012"], ["4021", "4022"]]
        self.vni_0 = ["1000", "1001", "1002"]
        self.vni_1 = ["2000", "2001", "2002"]
        self.vni_2 = ["3000", "3001", "3002"]
        self.vni_3 = ["4000", "4001", "4002"]
        self.sw0_vrf = ["emp", "mkt", "eng"]
        self.sw1_vrf = ["mkt", "sales", "eng"]
        self.sw2_vrf = ["emp", "sales", "eng"]
        self.sw3_vrf = ["eng", "emp", "sales"]
        self.sp_asn = [100, 200, 300, 400]
        self.sw_asn = [101, 201, 301, 401]
        self.sws_loopback_ip = [(lab_credentials.get('ip_1099')),(lab_credentials.get('ip_1364')),(lab_credentials.get('ip_2061')),(lab_credentials.get('ip_2104'))]
        self.zone_name = "Default"
        self.sw0_vlan = ["1000", "1100", "1200"]
        self.sw1_vlan = ["2000", "2100", "2200"]
        self.sw2_vlan = ["3000", "3100", "3200"]
        self.sw3_vlan = ["4000", "4100", "4200"]
        self.sw0_vmac = "10:20:30:a0:b0:c0"
        self.sw1_vmac = "a0:b0:c0:40:50:60"
        self.sw2_vmac = "a2:b2:c2:40:50:60"
        self.sw3_vmac = "90:80:70:11:22:33"
        self.sw0_expected_subnet = [self.tb_params['TGB1-ETH1'], self.tb_params['TGB2-ETH1']]
        self.sw1_expected_subnet = [self.tb_params['TGC1-ETH1'], self.tb_params['TGC2-ETH1']]
        self.sw2_expected_subnet = [self.tb_params['TGD1-ETH1'], self.tb_params['TGD2-ETH1']]
        self.sw3_expected_subnet = [self.tb_params['TGAB2-ETH1'], self.tb_params['TGAB1-ETH1']]
        self.sw0_vlan_intf = ["1/1/1","1/1/3",""]
        self.sw1_vlan_intf = ["1/1/3","1/1/4",""]
        self.sw2_vlan_intf = ["1/1/3","1/1/4",""]
        self.sw3_vlan_intf = ["1/1/1", "1/1/3", ""]
        self.sw_vxlan_intf = ["1/1/2","1/1/2","1/1/2","1/1/2"]
        self.sw0_vlan_intf_ip = [self.tb_params[f"SW-CX-B-{self.sw0_vlan_intf[0]}"],
                                 self.tb_params[f"SW-CX-B-{self.sw0_vlan_intf[1]}"],
                                 (lab_credentials.get('ip_1153'))]
        self.sw1_vlan_intf_ip = [self.tb_params[f"SW-CX-C-{self.sw1_vlan_intf[0]}"],
                                 self.tb_params[f"SW-CX-C-{self.sw1_vlan_intf[1]}"],
                                 (lab_credentials.get('ip_0969'))]
        self.sw2_vlan_intf_ip = [self.tb_params[f"SW-CX-D-{self.sw2_vlan_intf[0]}"],
                                 self.tb_params[f"SW-CX-D-{self.sw2_vlan_intf[1]}"],
                                 (lab_credentials.get('ip_1152'))]
        self.sw3_vlan_intf_ip = [self.tb_params[f"SW-CX-AB-{self.sw3_vlan_intf[0]}"],
                                 self.tb_params[f"SW-CX-AB-{self.sw3_vlan_intf[1]}"],
                                 (lab_credentials.get('ip_1013'))]
        self.roles = ["Employee","Mkt","Sales","Eng","Finance"]
        self.gpId = [101, 201, 301, 401, 3010]
        self.static_routes = [(lab_credentials.get('ip_2431')), (lab_credentials.get('ip_2452')), (lab_credentials.get('ip_2480')), (lab_credentials.get('ip_2537'))]
        self.sp_static_routes = [(lab_credentials.get('ip_2440')), (lab_credentials.get('ip_2463')), (lab_credentials.get('ip_2493')), (lab_credentials.get('ip_2580'))]
        self.rtmap_src_proto = {
            "SDWAN-OSPF": "ss-ospf",
            "SDWAN-BGP": "ss-bgp",
            "SDWAN-Local": "subshare",
            "Local": "local",
            "OSPF": "ospf",
            "BGP": "bgp"
        }
        self.exp_labels = ["MPLS1", "INET1", "LTE", "INET2", "MPLS2", "Voice", "Data"]
        self.acl_name = "vxlan"
        self.acl_config = [
            [10, 'any', 'permit']
        ]
        self.overlay_enable = True
        self.overlay_bonding_policy = 3
        self.overlay_cross_connect = False
        self.overlay_traffic_class = 1
        self.overlay_boost_traffic = False
        self.ol_name = "VxLAN"
        if self.beyond_9440:
            self.def_metric = "250"
        elif self.beyond_9400:
            self.def_metric = "100"
        self.def_metric = ["250", "100"]

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.clearpass_host = self.drive_data['clearpass_host'][0]
        self.clearpass_client_id =self.drive_data['clearpass_client_id'][0]
        self.clearpass_client_secret = self.drive_data['clearpass_client_secret'][0]
        self.clearpass_username =  self.drive_data['clearpass_username'][0]
        self.clearpass_password = self.drive_data['clearpass_password'][0]
        self.clearpass_service_file = self.drive_data['clearpass_service_file'][0]
        self.clearpass_service_name = self.drive_data['clearpass_service_name'][0]
        self.sp_name = ['ECVB', 'ECVC', 'ECVD', 'ECVA']
        self.sps = []
        for name in self.sp_name:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
            self.step.genInfo("%s" % self.sps[0])
            self.step.genInfo(" *** *** *** ")
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.sw_names=["SQA-AUTO9-SW-CX-B","SQA-AUTO9-SW-CX-C", "SQA-AUTO9-SW-CX-D", "SQA-AUTO9-SW-CX-AB"]
        self.sws = createSpecificVRInfo(self.sw_names)
        self.sw_sessions = []
        for sw in self.sws:
            self.sw_sessions.append(sw['vr_sess'])
        self.tg_names=["SQA-AUTO9-TGB1","SQA-AUTO9-TGB2","SQA-AUTO9-TGC1","SQA-AUTO9-TGC2","SQA-AUTO9-TGD1","SQA-AUTO9-TGD2","SQA-AUTO9-TGAB2","SQA-AUTO9-TGAB1"]
        self.tgs = createSpecificTgInfos(self.tg_names, 'full')
        self.beyond_9500 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0439')))
        self.beyond_9400 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0429')))
        self.beyond_9440 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0436')))
        self.beyond_9600 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0444')))
        self.gms_beyond960 = compareGMSVersion('9.6.0')
        assert_true(self.beyond_9400, "Feature not supported in this version, exiting")
        #add version check here
        self.gmsrest = GmsRest()
        self.gms_ip = GmsTestGlobals.getGMSHost()['mgmt_addr']
        self.step.genInfo('self.gms_ip: %s' % self.gms_ip)
        #self.flowHelp = FlowsHelpers()
        #self.flowthings = Flowlib()
        #self.vrlib = OSPF_VR_lib()
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.step.genInfo('Testbed Params: %s' % self.tb_params)
        self.init()

    def clearAllVRInfo(self,vrs):
        self.step.genStep("Clearing VR session")
        for vr in vrs:
            vr['vr_sess'].close()
            del vr['vr_sess']

    def enable_auto_subnet_sharing(self,sps):
        for spsession in sps:
            self.step.genInfo("enabling auto subnet sharing of local lan and wan interfaces")
            spsession.execute('system auto-subnet add-local-lan enable')
            spsession.execute('system auto-subnet add-local-wan enable')
            time.sleep(2)

    def Update_vrf_deployment(self,session,interface,vrf,vrf_zone_id=None):

        json_data = applianceGetBySp(RestURL.DEPLOYMENT, session)
        if vrf_zone_id==None:
            vrf_zone = getGmsRestSession(GmsRestURL.VRF_ZONES_MAP)
            zone_id=vrf_zone[str(vrf)]["0"]["id"]
        else:
            zone_id=vrf_zone_id
        for i in json_data["modeIfs"]:
            if i["ifName"]==interface:
                logger.info(i["applianceIPs"][0]["vrf"])
                for j in i["applianceIPs"]:
                    j["vrf"]=vrf
                    j["zone"] = zone_id
        self.step.genInfo(json_data)
        appliancePostBySp(RestURL.DEPLOYMENT, json_data, session)

    def config_cppm_services(self):

        self.cppm = clearpass_helper.Clearpass(self.clearpass_host, self.clearpass_client_id,
                                               self.clearpass_client_secret, self.clearpass_username,
                                               self.clearpass_password)
        file_path = os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/"
        self.cppm.cppm_delete_service_by_name(self.clearpass_service_name)
        time.sleep(20)
        self.cppm.cppm_parse_file_add_service(file_path + "/" + self.clearpass_service_file,
                                              "MAC Authentication", position=7)

    def config_vlan_for_port_access_role_on_switch(self, session, role, vlanId):
        self.step.genStep("Configure Vlan %s for the port access role %s on switch"%(vlanId,role))
        role_cmd = ["config term", "port-access role %s"%role, "vlan access %s"%vlanId, "end"]
        for cmd in role_cmd:
            session.execute(cmd)

    def config_Vrf_On_Switch(self, session, vrf, rd_import, rd_export):
        self.step.genStep("Configure segments %s on switch"%vrf)
        vrf_cmd = ["config term", "vrf %s"%vrf,
                   "rd %s:%s"%(rd_import,rd_export),
                   "route-target import %s:%s evpn"%(rd_import,rd_export),
                   "route-target export %s:%s evpn"%(rd_export,rd_import),
                   "end"]
        for cmd in vrf_cmd:
            session.execute(cmd)

    def create_Loopback_On_Switch(self,session,loopback_ip,vmac):
        self.step.genInfo("Create a loopback interface and virtual mac address")
        lo_cmd = ["config term", "interface loopback 0", "ip address %s/32" % loopback_ip, "end"]
        for cmd in lo_cmd:
            session.execute(cmd)
        session.execute("config term")
        session.execute("virtual-mac %s" % vmac)

    def config_Evpn_On_Switch(self,session, vlan_id,vrf, vlan_intf_ip,vlan_intf='',mask="/24",add_intf=True):
        self.step.genStep("Configure evpn on switch")

        self.step.genInfo("Create Vlan and attach the vrf to it and configure the interface ip address to the vlan")
        vlan_cmd = ["config terminal","vlan %s"%vlan_id,"interface vlan %s"%vlan_id, "vrf attach %s"%vrf, "ip address %s%s"%(vlan_intf_ip,mask), "end"]
        for cmd in vlan_cmd:
            session.execute(cmd)
        if add_intf:
            self.step.genInfo("Configure Interface with vlan details")
            intf_cmd = ["config terminal", "interface %s"%vlan_intf, "no routing", "vlan access %s"%vlan_id, "end"]
            for cmd in intf_cmd:
                session.execute(cmd)

        self.step.genInfo("Configuring EVPN")
        evpn_cmd = ["config terminal","evpn", "vlan %s"%vlan_id, "rd auto", "route-target export auto", "route-target import auto", "end"]
        for cmd in evpn_cmd:
            session.execute(cmd)

    def config_VxLAN_on_Switch(self,session, vni,vrf, src_ip,vxlan_id=1):
        self.step.genStep("configure VxLAN on switch")
        vxlan_cmd = ["config term","interface vxlan %s"%vxlan_id, "source ip %s"%src_ip, "no shutdown",
                     "vni %s"%vni,"vrf %s"%vrf, "routing", "end"]
        for cmd in vxlan_cmd:
            session.execute(cmd)
        orig_session_prompt = '[a-zA-Z0-9_\\-()@:~]+[$#]'
        session.execute("config term")
        session.execute("interface vxlan %s"%vxlan_id)
        session.sendline('inter-vxlan-bridging-mode static-evpn')
        session.PROMPT = "Do you want to continue (y/n)?"
        session.prompt()
        session.sendline('y')
        session.PROMPT = orig_session_prompt
        session.prompt()
        session.sendline('shutdown')
        session.PROMPT = "Do you want to continue (y/n)?"
        session.prompt()
        session.sendline('y')
        session.PROMPT = orig_session_prompt
        session.prompt()
        session.execute("no shut")
        session.execute("end")
        #session.execute('y | inter-vxlan-bridging-mode static-evpn')


    def config_BGP_EVPN_on_Switch(self,session, as_no, neigh_ip, remote_as):
        self.step.genStep("Configure BGP EVPN on switch")
        bgp_cmd = ["config term", "clear bgp *", "router bgp %s"%as_no,
                   "neighbor %s remote-as %s"%(neigh_ip, remote_as),
                   "neighbor %s description BGP-switch"%neigh_ip,
                   "neighbor %s update-source loopback 0"%neigh_ip,
                   "no neighbor %s shutdown"%neigh_ip,
                   "address-family l2vpn evpn",
                   "neighbor %s activate"%neigh_ip,
                   "neighbor %s send-community both"%neigh_ip,
                   "exit-address-family",
                    "end"]
        for cmd in bgp_cmd:
            session.execute(cmd)

    def config_BGP_EVPN_VRF_On_Switch(self, session, vrf, as_no):
        self.step.genStep("Configure BGP EVPN on switch on Vrf %s"%vrf)
        bgp_vrf_cmd = ["config term", "router bgp %s" % as_no,
                   "vrf %s" % vrf,
                   "address-family ipv4 unicast",
                   "redistribute connected",
                   "redistribute static",
                   "exit-address-family",
                   "end"]
        for cmd in bgp_vrf_cmd:
            session.execute(cmd)

    def config_Routemap_On_Switch(self,session, rtmap_name, action="permit", seq="10", local_pref="", prefix="",
                                  match_community="",set_community="",metric="",as_path_prepend="",config=True):
        if config == False:
            self.step.genStep("Unconfigure Routemap on switch")
            rtmap_cmds = ['config terminal',f'no route-map {rtmap_name}']
            for cmd in rtmap_cmds:
                session.execute(cmd)
            return
        else:
            self.step.genStep("Configure Routemap on switch")
            rtmap_cmds = ['config terminal',
                            f'route-map {rtmap_name} {action} seq {seq}',
                            f'match ip address prefix-list {prefix},'
                            f'match community {match_community}',
                            f'set community {set_community}',
                            f'set local-preference {local_pref}',
                            f'set metric {metric}',
                            f'set as-path prepend {as_path_prepend}',"end"]
            for cmd in rtmap_cmds:
                session.execute(cmd)



    def apply_rtmap_to_BGP_On_Switch(self,session,asn,rtmap_name,neighbor,dir="out",apply=True):
        self.step.genStep(f"Apply {dir}bound rtmap {rtmap_name} to BGP")
        if apply:
            config = ""
        else:
            config = "no"
        rtmap_cmd = ["config terminal",f"router bgp {asn}",
                     'address-family l2vpn evpn',
                     f'{config} neighbor {neighbor} route-map {rtmap_name} {dir}',"end"]
        for cmd in rtmap_cmd:
            session.execute(cmd)
        self.step.genInfo("Do soft reset for BGP config to kick in")
        session.execute("clear bgp l2vpn evpn * soft")
        session.execute("clear bgp *")

    def config_Static_Routes_On_Switch(self,session, host_nw, nexthop_ip):
        self.step.genStep("Configuring static route on switch to reach the network %s"%host_nw)
        session.execute("config terminal")
        session.execute("ip route %s %s"%(host_nw,nexthop_ip))

    def config_Routes_On_VRF_On_Switch(self,session,network,nexthop_intf,vrf,add_route=True,subnet_mask='24'):
        networkIP = f"{network}/{subnet_mask}"
        # Create an IPv4Network object
        subnet = str(ipaddress.ip_network(networkIP, strict=False))
        self.step.genStep("Configure static route on vrf for the subnet %s"%subnet)
        session.execute("config terminal")
        if add_route:
            session.execute(f"ip route {subnet} {nexthop_intf} vrf {vrf}")
        else:
            session.execute(f"no ip route {subnet} {nexthop_intf} vrf {vrf}")

    def config_loopback_orch(self,loopback_pool_subnet, loopback_inf_id="20000",vrf_id="0"):
        self.step.genStep("Configuring Looback orchestration")
        loopback_orch_data = {
                "loopbackPool": loopback_pool_subnet,
                "interfaces": {
                  loopback_inf_id: {
                    "mgmtIp": False,
                    "label": "",
                    "zone": 0
                  }
                }
        }

        if self.gms_beyond960:
            loopback_orch_data = {
                "ipv4": loopback_orch_data
            }

        json_data = {
            vrf_id: loopback_orch_data
        }
        postGmsRestSession(GmsRestURL.LOOPBACK_ORCH, json_data)
        time.sleep(30)

    def add_Vrf(self):
        self.vrf_init()
        self.enable_vrf()
        self.add_segments(self.all_segments)
        self.enableSubnetSharing_vrf(sps=self.sps)

    def get_seg_zone_id(self,seg_name = "Default",zone_name = "Default"):
        self.step.genStep('Get Zone id which is derived from zone name and segments name')
        seg_zone_maps= getGmsRestSession(GmsRestURL.VRF_SEGMENT_ZONES_MAP)
        for vrf_zone in seg_zone_maps:
            if vrf_zone['zoneName'] == zone_name and vrf_zone['vrfName'] == seg_name:
                zoneId =  vrf_zone['zoneId']
                vrfId = vrf_zone['vrfId']
                break
        return [vrfId,zoneId]

    def get_Fabric_Id(self,role="",gpid=""):
        self.step.genStep(f"Get the Fabric ID for the given role {role}")
        roles_configured = getGmsRestSession(GmsRestURL.ROLES)
        fabric_id = 0
        # Loop through the roles and update based on conditions
        for roleid in list(roles_configured.keys()):  # Iterate over a copy of the keys
            if roles_configured[roleid]['role_str'] == role:
                fabric_id = roleid
            elif roles_configured[roleid]['gpid'] == gpid:
                fabric_id = roleid

        self.step.genInfo(f"Fabric ID for the given role {role} is {fabric_id}")
        return int(fabric_id)



    def config_Vxlan_On_SP(self,sp,vni='0',seg_name="Default",zone_name="Default",role=0,port="4789",vtepIf="lo20000",config=True):
        self.step.genStep("Configure VXLAN on SP")
        [vrfId,zoneId]=self.get_seg_zone_id(seg_name,zone_name)
        vxlan_config ={
            "port": port,
            "vtepIf":vtepIf
        }
        vni_map_data = applianceGetBySp(RestURL.VXLAN_SEGVNIMAP,sp)
        if config:
            segvnimap_data={
                str(vrfId): {
                    "vni": vni,
                    "zoneId": zoneId,
                    "role": role
                }
            }
            vni_map_data.update(segvnimap_data)
            self.step.genInfo(f"VNI MAP: {vni_map_data}")
            appliancePostBySp(RestURL.VXLAN_CONFIG, vxlan_config, sp)
        else:
            vni_map_data.pop(str(vrfId),None)
        appliancePostBySp(RestURL.VXLAN_SEGVNIMAP, vni_map_data, sp)
        time.sleep(5)

    def config_OSPF_On_VRF(self,sp,vrfId,enable=True,rtmap="default_rtmap_to_ospf"):
        self.step.genStep("Configure OSPF on VRF")
        ospf_system= applianceGetBySp(RestURL.VRF_OSPF_CONFIG_SYSTEM %vrfId,sp)
        ospf_json ={
            "redistMapToOSPF": rtmap,
            "enable": enable,
            "routerId": sp["mgmt_addr"],
            "opaque_enable": True
        }
        ospf_system.update(ospf_json)
        response=appliancePostBySp(RestURL.VRF_OSPF_CONFIG_SYSTEM % vrfId, ospf_system, sp)
        self.step.genInfo(response)

    def config_OSPF_On_Intf(self,sp,vrfId,intf,areaId=("0.0.0.0"),admin_status=True):
        self.step.genStep("Configure OSPF on intferface %s"%intf)
        ospf_intf_json = applianceGetBySp(RestURL.VRF_OSPF_CONFIG_INTF %vrfId,sp)
        intf_json= {
                intf : {
                    "cost": 1,
                    "area": areaId,
                    "authKey": "",
                    "md5Password": "",
                    "authType": "None",
                    "comment": "",
                    "priority": 1,
                    "transmitDelay": 1,
                    "retransmitInterval": 4,
                    "helloInterval": 10,
                    "deadInterval": 40,
                    "md5Key": 0,
                    "adminStatus": admin_status,
                    "bfdDesired": False
            }
        }
        ospf_intf_json.update(intf_json)
        appliancePostBySp(RestURL.VRF_OSPF_CONFIG_INTF % vrfId,ospf_intf_json, sp)

    def config_OSPF_Area_On_VRF(self,sp,vrfId,areaId=("0.0.0.0"),redist=True,summary=True):
        self.step.genStep("Configure OSPF areas on SP")
        ospf_area_json = applianceGetBySp(RestURL.VRF_OSPF_CONFIG_AREAS % vrfId, sp)
        area_json = {
            vrfId: {
                areaId: {
                    "area_type": 0,
                    "redist": redist,
                    "summary": summary,
                    "translator_role": 0
                }
            }
        }
        ospf_area_json.update(area_json)
        appliancePostBySp(RestURL.VRF_OSPF_CONFIG_AREAS % vrfId, ospf_area_json, sp)

    def verify_OSPF_Status_On_SP(self,sp,vrfId,intf,neigh_state='Full',admin_status="Up"):
        time.sleep(10)
        self.step.genStep("Verify OSPF Status on SP")
        ospf_status_json = applianceGetBySp(RestURL.VRF_OSPF_NEIGHBOR_STATE % vrfId, sp)
        assert_true(ospf_status_json['neighborCount'] > 0)
        pass_flag = 0
        for i in range(0,len(ospf_status_json['neighborState'])):
            if ospf_status_json['neighborState'][i]['interfaceName'] == intf:
                assert_equal(ospf_status_json['neighborState'][i]['neighbor_state'],neigh_state)
                assert_equal(ospf_status_json['neighborState'][i]['admin_status'], admin_status)
                pass_flag = 1
                break
        assert_true(pass_flag,"OSPF neighborship is not in %s"%neigh_state)

    def config_OSPF_On_Switch_VRF(self,session,vrf,rtr_id,area=("0.0.0.0")):
        self.step.genStep("Configure OSPF on VRF of Switch")
        ospf_cmds = ["end","config terminal","router ospf 1 vrf %s"%vrf,"router-id %s"%rtr_id,
                    "redistribute connected","redistribute static","area %s"%area,"end"]
        for cmd in ospf_cmds:
            session.execute(cmd)

    def config_Loopback_Intf_On_Switch(self,session,loopback_intf,vrf,loopback_ip):
        self.step.genStep("Configure Loopback interface on switch")
        intf_cmds = ["end","config terminal","vrf %s"%vrf,"interface loopback %s"%loopback_intf,
                     "vrf attach %s"%vrf,"ip address %s"%loopback_ip,"end"]
        for cmd in intf_cmds:
            session.execute(cmd)

    def config_OSPF_On_Switch_Intf(self,session,intf,vrf,intf_ip,area=("0.0.0.0")):
        self.step.genStep("Configure OSPF on Interface %s and attach the vrf %s"%(intf,vrf))
        ospf_intf_cmds = ["end","config terminal","interface %s"%intf, "vrf attach %s"%vrf,
                          "ip address %s/24"%intf_ip,"ip ospf 1 area %s"%area]
        for cmd in ospf_intf_cmds:
            session.execute(cmd)


    def config_ClearPass_On_Switch(self,session,serverIP,key="ecorg"):
        self.step.genStep("Configure clearpass server on CX Switch client interface i.e the one connected to tg")
        cppm_cmd = ["config term","aaa group server radius clearpass","server %s vrf mgmt"%serverIP,
                    "exit","ip source-interface radius %s"%serverIP,
                    "radius-server host %s key plaintext %s vrf mgmt"%(serverIP,key),
                    "aaa authentication port-access mac-auth", "radius server-group clearpass","enable","end"]
        for cmd in cppm_cmd:
            session.execute(cmd)

    def config_PortAcess_On_Switch_Intf(self,session,client_intf, role, vlanId):
        self.step.genStep("Configure clearpass server on CX Switch client interface i.e the one connected to tg %s"%client_intf)
        intf_cmd = ["config term", "interface %s"%client_intf,"port-access onboarding-method concurrent enable",
                    "aaa authentication port-access allow-cdp-bpdu", "aaa authentication port-access allow-lldp-bpdu",
                    "aaa authentication port-access client-limit 10", "client track ip enable","client track ip update-interval 60",
                    "aaa authentication port-access mac-auth","enable","shutdown","no shutdown","end"]
        for cmd in intf_cmd:
            session.execute(cmd)
        port_access_cmds = ["config term", "port-access role %s"%role, "associate gbp %s"%role, "vlan access %s"%vlanId, "end"]

        for cmd in port_access_cmds:
            session.execute(cmd)


    def clear_Roles_on_Switch(self,session,role):
        self.step.genStep("Clearing all gbp and port-access for role %s on CX Switch %s"%(role,session.session['name']))
        gbp_cmds = ["config terminal", "no port-access role %s"%role,"no port-access gbp %s"%role, "no class gbp-ip %s"%role, "no class gbp-mac %s"%role, "no gbp role %s"%role, "end"]
        for cmd in gbp_cmds:
            session.execute(cmd)

    def config_Roles_on_Switch(self, session, role, gpId):
        self.step.genStep("Configure VxLAN roles on switch")
        gbp_cmds = ["config terminal","gbp enable","gbp role %s %s"%(role,gpId)]
        gbp_policies = ["class gbp-ip %s"%role, "10 match any any %s count"%role,
                        "class gbp-mac %s"%role, "10 match any %s arp count"%role, "exit"]
        port_access_cmds = ["port-access gbp %s"%role, "10 class gbp-mac %s"%role, "20 class gbp-ip %s"%role,"exit"
                            "port-access event-log client",
                            "port-access role %s"%role, "associate gbp %s"%role, "end"]
        for cmd in gbp_cmds:
            session.execute(cmd)
        self.step.genInfo("Configuring GBP policies")
        for cmd in gbp_policies:
            session.execute(cmd)
        for cmd in port_access_cmds:
            session.execute(cmd)

    def add_static_route_SP(self,sp,intf,network,nexthopIP,dir="ANY",zoneID=65534,metric=50,gms_marked=False,comment='',subnet_mask=24):
        self.step.genStep("Get the subnet address from the given network ip with mask as /24")
        networkIP = f"{network}/{subnet_mask}"
        # Create an IPv4Network object
        subnet = str(ipaddress.ip_network(networkIP, strict=False))
        self.step.genStep("configuring static route on SP to reach nw %s"%subnet)
        route_json = {
                      subnet: {
                        "nhop": {
                          nexthopIP: {
                            "interface": {
                              intf: {
                                "comment": comment,
                                "dir": dir,
                                "gms_marked": gms_marked,
                                "metric": metric,
                                "zone_id": zoneID
                              }
                            }
                          }
                        }
                      }
                    }
        appliancePostBySp(RestURL.SUBNETS3_CONFIGURED_ADDMULTIPLE, route_json, sp)

    def config_Local_Route_On_SP(self,sp,subnet,vrf,intf='default',next_hop=('0.0.0.0'),metric="50",comment='',subnet_mask='24',zone='',vxlan=False,add=True):
        self.step.genStep("Add/Update Local or static route on SP on vrf %s"%vrf)
        if zone == '':
            zone = self.zone_name
        [vrfId, zoneId] = self.get_seg_zone_id(vrf, zone)
        subnets_configured = applianceGetBySp(RestURL.VRF_SUBNETS3_CONFIGURED %vrfId,sp)
        prefix = f"{subnet}/{subnet_mask}"
        subnet = str(ipaddress.ip_network(prefix, strict=False))
        add_route = {
            "prefix": {
                subnet: {
                    "nhop":{
                        next_hop: {
                            "interface": {
                                intf: {
                                    "metric":int(metric),
                                    "zone_id":int(zoneId),
                                    "vxlan":vxlan
                                }
                            }
                        }
                    }
                }
            }
        }
        if add:
            subnets_configured.update(add_route)
        else:
            if subnets_configured != {}:
                subnets_configured['prefix'].pop(subnet,None)

        appliancePostBySp(RestURL.VRF_SUBNETS3_CONFIGURED % vrfId,subnets_configured, sp)
        time.sleep(10)

    def config_BGP_Peer_on_SP(self,sp,remote_asn,neighIP,intf,admin_status=True,config=True):
        if config:
            self.step.genStep("Configure BGP Peers on SP")
            bgp_peer_config = applianceGetBySp(RestURL.BGP_CONFIG_NEIGHBOR, sp)
            peer_config = {
                neighIP: {
                    "self": neighIP,
                    "as_override": False,
                    "bfd_desired": False,
                    "directly_connected": False,
                    "enable": admin_status,
                    "evpn": True,
                    "gms_marked": False,
                    "hold": 90,
                    #"import_rtes": True,
                    #"in_med": 0,
                    "ka": 30,
                    "lcl_interface": intf,
                    "next_hop_self": False,
                    "password": "",
                    "remote_as": remote_asn,
                    "rtmap_inbound": "default_rtmap_bgp_inbound_br",
                    "rtmap_outbound": "default_rtmap_bgp_outbound_br",
                    "store_received_routes": False,
                    "type": "Branch"
                }
            }
            bgp_peer_config.update(peer_config)
        else:
            self.step.genStep("UnConfigure BGP Peers on SP")
            bgp_peer_config = {}
        appliancePostBySp(RestURL.BGP_CONFIG_NEIGHBOR,bgp_peer_config, sp)
        self.step.genStep("BGP Peer config updated successfully")


    def config_BGP_on_SP(self,sp,asn,rtr_id,remote_asn='',neighIP='',loopbackIntf="lo20000",enable=True,admin_status=True,config=True):
        if config:
            self.step.genStep("Configure system level BGP on appliance")
            self.step.genInfo("configure neigh as cx switch")
            bgp_config = applianceGetBySp(RestURL.BGP_CONFIG, sp)
            bgp_json = {
                "asn": asn,
                "enable": enable,
                "enable_gms_marked": False,
                "graceful_restart_en": False,
                "log_nbr_msgs": True,
                "max_restart_time": 120,
                "remote_as_path_advertise": False,
                "route_target": {
                    "0" : {
                        "self": 0,
                        "export": "0:0",
                        "import": "0:0"
                    }
                },
                "rtr_id": rtr_id,
                "stale_path_time": 150
            }
            bgp_config.update(bgp_json)
        else:
            self.step.genStep("UnConfigure system level BGP on appliance")
            bgp_config = {}
        appliancePostBySp(RestURL.BGP_CONFIG, bgp_config, sp)
        if neighIP != "":
            self.config_BGP_Peer_on_SP(sp=sp,remote_asn=remote_asn,neighIP=neighIP,intf=loopbackIntf,admin_status=admin_status,config=config)
        self.step.genInfo("BGP config posted successfully")


    def config_BGP_On_VRF_SP(self,sp,asn,vrf_id,rtr_id,rt_import,rt_export,multiple_rt=False,enable=True,config=True):
        if vrf_id != 0:
            if config:
                self.step.genStep("Configuring BGP on VRF")
                vrf_bgp_json = {
                    "asn": asn,
                    "enable": enable,
                    "enable_gms_marked": False,
                    "graceful_restart_en": False,
                    "log_nbr_msgs": True,
                    "max_restart_time": 120,
                    "remote_as_path_advertise": False,
                    "route_target": {
                        "0": {
                            "self": 0,
                            "export": f"{rt_export}:{rt_import}",
                            "import": f"{rt_import}:{rt_export}"
                        }
                    },
                    "rtr_id": rtr_id,
                    "stale_path_time": 150
            }
                if multiple_rt:
                    self.step.genInfo("Configuring multiple route targets")
                    multi_rt = {
                        "1": {
                            "self": 1,
                            "export": f"{rt_export}:{rt_import}",
                            "import": f"{rt_import}:{rt_export}"
                        }
                    }
                    vrf_bgp_json['route_target'].update(multi_rt)
            else:
                self.step.genStep("UnConfiguring BGP on VRF")
                vrf_bgp_json = {}
        appliancePostBySp(RestURL.BGP_CONFIG_VRF %vrf_id, vrf_bgp_json, sp)
        self.step.genInfo(f"BGP config on vrf {vrf_id} is posted sucessfully")


    def get_loopback_ip(self,sps):
        self.step.genStep("Get loopback ip of appliance")
        sp_loopback_ips = []
        for sp in sps:
            loopback_resp=applianceGetBySp(RestURL.LOOPBACK,sp)
            loopback_IP = loopback_resp[f'lo{self.loopback_inf_id}']["ipaddr"]
            sp_loopback_ips.append(loopback_IP)
        return sp_loopback_ips

    def configure_evpn_on_sp_and_switch(self,vrf, zone_id, loopback_ip, sp, vni, seg_name, sp_asn,sw_asn, rd_import, rd_export, rtr_id,
                                        session, vlan_id, vlan_intf_ip, vlan_intf, src_ip, role, vlan):
        self.step.genStep("Add segment %s to VxLAN On SP and enable BGP on it" % seg_name)
        self.config_Vxlan_On_SP(sp=sp, vni=vni, seg_name=seg_name)
        self.step.genStep("Enable BGP on vrf %s" % seg_name)
        self.config_BGP_On_VRF_SP(sp=sp, vrf_id=vrf, asn=sp_asn, rt_import=rd_import, rt_export=rd_export, rtr_id=rtr_id)

        self.step.genStep("Configuration on switch")
        self.step.genInfo("RT import and export on Switch are mirror i.e import is export and export is import of the values configured on SP Appliance")
        self.config_Vrf_On_Switch(session=session, vrf=seg_name, rd_import=rd_export, rd_export=rd_import)
        self.config_Evpn_On_Switch(session=session, vlan_id=vlan_id, vrf=seg_name, vlan_intf_ip=vlan_intf_ip,
                                   vlan_intf=vlan_intf)
        self.config_VxLAN_on_Switch(session=session, vni=vni, vrf=seg_name, src_ip=src_ip)
        self.config_BGP_EVPN_VRF_On_Switch(session=session, vrf=seg_name, as_no=sw_asn)
        self.config_PortAcess_On_Switch_Intf(session=session, client_intf=vlan_intf, role=role, vlanId=vlan)

    def verify_BGP_State_On_SP(self,sp,peerIP,state="Up",peer_state="Up"):
        self.step.genStep("Verify BGP state on SP")
        pass_flag = 0
        for loop in range(0,10):
            try:
                bgp_state=applianceGetBySp(RestURL.BGP_STATE,sp)
                for i in range(0,len(bgp_state['neighbor']['neighborState'])):
                    if bgp_state['neighbor']['neighborState'][i]['peer_ip'] == peerIP:
                        if state == "Up" and peer_state == "Up":
                            assert_true(bgp_state['neighbor']['neighborState'][i]['peer_state_str'],"Established")
                            self.step.genInfo("BGP is established")
                        elif state=="AdminDown":
                            assert_true(bgp_state['neighbor']['neighborState'][i]['peer_state_str'], "Admined Down")
                            self.step.genInfo("BGP is in Admin down state")
                        else:
                            assert_true(bgp_state['neighbor']['neighborState'][i]['peer_state_str'], "Idle")
                            self.step.genInfo("BGP is in Idle state as peer_state is %s"%peer_state)
                        pass_flag=1

                if pass_flag:
                    break
            except AssertionError as e:
                time.sleep(10)
        return pass_flag


    def verify_EVPN_Routes_learned_On_SP(self,sp,vrfId,expected_subnet,learned_from,expected_vni,metric="",community="",enabled=True):
        if metric=="":
            metric=self.def_metric
        vrf_json = applianceGetBySp(RestURL.VRF_SEGMENTS, sp)
        vrf = vrf_json[str(vrfId)]['name']
        self.step.genStep("Verify Routes Learned via BGP EVPN on VRF %s on SP %s"%(vrf,sp['name']))
        pass_flag = 0
        time.sleep(10)
        expected_subnet=self.get_network_address(expected_subnet, '24')
        routes_learned= applianceGetBySp(RestURL.VRF_SUBNETS3_ALL %vrfId,sp)
        if routes_learned:
            for i in range(0,len(routes_learned['subnets']['entries'])):
                if str(expected_subnet) in routes_learned['subnets']['entries'][i]['state']['prefix']:
                    #assert_equal(routes_learned['subnets']['entries'][i]['state']['learnedFromIp'],learned_from)
                    assert_equal(routes_learned['subnets']['entries'][i]['state']['routeType'],'EBGP')
                    assert_true(routes_learned['subnets']['entries'][i]['state']['learned_bgp'])
                    assert_true(routes_learned['subnets']['entries'][i]['state']['evpnEnabled'])
                    if not self.beyond_9500:
                        assert_equal(routes_learned['subnets']['entries'][i]['state']['peerType'], 'OTH')
                    else:
                        assert_equal(routes_learned['subnets']['entries'][i]['state']['peerType'],'EVPN')
                        assert_equal(routes_learned['subnets']['entries'][i]['state']['vni'], expected_vni)
                    #assert_equal(routes_learned['subnets']['entries'][i]['state']['nextHop'],learned_from)
                    assert_true(str(routes_learned['subnets']['entries'][i]['state']['metric']) in metric)
                    assert_equal(routes_learned['subnets']['entries'][i]['state']['community'], community)
                    self.step.genInfo("Expected Route %s is learned via BGP EVPN on SP %s on respective vrf"%(expected_subnet,sp['name']))
                    pass_flag = 1
                    break
            if (pass_flag == 0) and (enabled == False):
                self.step.genInfo("BGP EVPN peer is disabled and routes are withdrawn")
                pass_flag = 1
        assert_true(pass_flag)

    def verify_EVPN_Routes_learned_On_SP_With_SubnetSharing(self, sp, vrfId, expected_subnet, learned_from,
                                                            learn_routes=True,metric="",proto="BGP",community=""):
        if metric=="":
            metric=self.def_metric
        vrf_json = applianceGetBySp(RestURL.VRF_SEGMENTS,sp)
        vrf = vrf_json[str(vrfId)]['name']
        self.step.genStep("Verify BGP Routes are Learned via subnet sharing on VRF %s on appliance %s"%(vrf,sp['name']))
        pass_flag = 0
        time.sleep(10)
        expected_subnet = self.get_network_address(expected_subnet, '24')
        routes_learned = applianceGetBySp(RestURL.VRF_SUBNETS3_ALL % vrfId, sp)
        if routes_learned:
            for i in range(0, len(routes_learned['subnets']['entries'])):
                    if str(expected_subnet) in routes_learned['subnets']['entries'][i]['state']['prefix']:
                        #assert_equal(routes_learned['subnets']['entries'][i]['state']['learnedFromIp'], learned_from)
                        if proto == "BGP":
                            assert_equal(routes_learned['subnets']['entries'][i]['state']['routeType'], 'EBGP')
                            assert_true(routes_learned['subnets']['entries'][i]['state']['learned_bgp'])
                            assert_false(routes_learned['subnets']['entries'][i]['state']['evpnEnabled'])
                            assert_equal(routes_learned['subnets']['entries'][i]['state']['peerType'], 'BR')
                        elif proto == "OSPF":
                            assert_true(routes_learned['subnets']['entries'][i]['state']['learned_ospf'])

                        assert_true(str(routes_learned['subnets']['entries'][i]['state']['metric']) in metric)
                        assert_equal(routes_learned['subnets']['entries'][i]['state']['community'], community)
                        self.step.genInfo("Expected Route %s is learned via subnet sharing on SP %s"%(expected_subnet,sp['name']))
                        pass_flag = 1
                        break
        if (learn_routes == False) and (pass_flag == 0):
                self.step.genInfo("As expected, Routes are not learnt for the expected subnet %s on SP %s"%(expected_subnet,sp['name']))
                pass_flag = 1
        assert_true(pass_flag)

    def update_port_access_vlan(self, session, role, vlanId, config=True):
        self.step.genInfo("Update port access for the new vlan")
        if config:
            port_cmd = ["conf t", f"port-access role {role}", f"associate gbp {role}", f"vlan access {vlanId}", "exit"]
        else:
            port_cmd = ["conf t", f"port-access role {role}", f"associate gbp {role}", f"no vlan access {vlanId}", "exit"]
        for cmd in port_cmd:
            session.execute(cmd)


    def parse_bgp_ip_unicast_route(self, session, route, vrf, type="ipv4", mask="24",
                                     nexthop=None, local_pref=None, as_path=None, communities=None, ext_communities=None):
        """
        Fetch and parse BGP route details from a given output string, and validate the parsed values
        against provided expected values.

        Args:
            session (object): The session object used to execute commands.
            route (str): The route prefix to query.
            vrf (str): The VRF name.
            type (str): The address family type (default is "ipv4").
            mask (str): The subnet mask length (default is "24").
            community (str): Optional BGP community to validate (not used in this implementation).
            network (str, optional): Expected network value for validation.
            nexthop (str, optional): Expected nexthop value for validation.
            metric (str, optional): Expected metric value for validation.
            local_pref (str, optional): Expected local preference value for validation.
            as_path (str, optional): Expected AS-Path value for validation.
            communities (str, optional): Expected Communities value for validation.
            ext_communities (str, optional): Expected Ext-Communities value for validation.

        Returns:
            dict: A dictionary containing the parsed route details.
        """
        # Compute the full subnet address
        network = str(self.get_network_address(route, mask)) + '/24'

        # Execute the command to fetch the BGP route details
        output = session.execute(f"show bgp vrf {vrf} {type} unicast {network}")

        # Initialize dictionary to store parsed details
        route_details = {}

        # Extract fields using regular expressions
        network_match = re.search(r'Network\s+:\s+([\d.\/]+)', output)
        nexthop_match = re.search(r'Nexthop\s+:\s+([\d.]+)', output)
        local_pref_match = re.search(r'Local Pref\s+:\s+(\d+)', output)
        as_path_match = re.search(r'AS-Path\s+:\s+([\d\s]+)', output)
        communities_match = re.search(r'Communities\s*:\s*([\d:,\s]+)', output)
        ext_communities_match = re.search(r'Ext-Communities\s+:\s+([:RT\d\s]+)', output)

        # Populate route_details dictionary if matches are found
        if network_match:
            route_details['Network'] = network_match.group(1)
        if nexthop_match:
            route_details['Nexthop'] = nexthop_match.group(1)
        if local_pref_match:
            route_details['Local Pref'] = local_pref_match.group(1)
        if as_path_match:
            route_details['AS-Path'] = as_path_match.group(1).strip()
        if communities_match:
            communities_str = communities_match.group(1).strip()
            # Split the string by comma and strip any surrounding whitespace from each element
            communities_list = [community.strip() for community in communities_str.split(',')]
            route_details['Communities'] = communities_list
        if ext_communities_match:
            route_details['Ext-Communities'] = ext_communities_match.group(1).strip()

        # Validate parsed values with the provided parameters
        if network is not None:
            assert_equal(route_details.get('Network'), network,
                         f"Assertion failed for Network: expected '{network}', got '{route_details.get('Network')}'")
        if nexthop is not None:
            assert_equal(route_details.get('Nexthop'), nexthop,
                         f"Assertion failed for Nexthop: expected '{nexthop}', got '{route_details.get('Nexthop')}'")
        if local_pref is not None:
            assert_equal(route_details.get('Local Pref'), local_pref,
                         f"Assertion failed for Local Pref: expected '{local_pref}', got '{route_details.get('Local Pref')}'")
        if as_path is not None:
            assert_equal(route_details.get('AS-Path'), str(as_path),
                         f"Assertion failed for AS-Path: expected '{as_path}', got '{route_details.get('AS-Path')}'")
        if communities is not None:
            for community in route_details.get('Communities'):
                assert_true(community in route_details.get('Communities'),
                         f"Assertion failed for Communities: expected '{communities}', got '{communities_list}'")
        if ext_communities is not None:
            assert_equal(route_details.get('Ext-Communities'), ext_communities,
                         f"Assertion failed for Ext-Communities: expected '{ext_communities}', got '{route_details.get('Ext-Communities')}'")

        return route_details

    def parse_VxLAN_Interface_Output(self,session):

        self.step.genStep("verify VxLAN status on switch")
        output=session.execute("show interface vxlan 1")
        # Splitting the output by lines
        lines = output.strip().splitlines()

        # Initializing dictionary to store the parsed data
        parsed_data = {
            "interface": None,
            "admin_state": None,
            "description": None,
            "underlay_vrf": None,
            "destination_udp_port": None,
            "vtep_source_ipv4_address": None,
            "inter_vxlan_bridging_mode": None,
            "vn_info": []
        }

        # Iterating over the lines to parse the data
        for i, line in enumerate(lines):
            line = line.strip()

            if line.startswith("Interface"):
                parsed_data["interface"] = line.split()[1]
            elif line.startswith("Admin state"):
                parsed_data["admin_state"] = line.split()[-1]
            elif line.startswith("Description"):
                parsed_data["description"] = line.split(":")[-1].strip()
            elif line.startswith("Underlay VRF"):
                parsed_data["underlay_vrf"] = line.split(":")[-1].strip()
            elif line.startswith("Destination UDP port"):
                parsed_data["destination_udp_port"] = line.split(":")[-1].strip()
            elif line.startswith("VTEP source IPv4 address"):
                parsed_data["vtep_source_ipv4_address"] = line.split(":")[-1].strip()
            elif line.startswith("Inter vxlan bridging mode"):
                parsed_data["inter_vxlan_bridging_mode"] = line.split(":")[-1].strip()
            elif line.startswith("VNI"):
                # Parsing the VNI information
                for vn_line in lines[i + 2:]:
                    vn_parts = vn_line.split()
                    vn_info = {
                        "vni": vn_parts[0],
                        "routing": vn_parts[1],
                        "vlan": vn_parts[2],
                        "vrf": vn_parts[3],
                        "vtep_peers": vn_parts[4] if len(vn_parts) > 4 else None,
                        "origin": vn_parts[5] if len(vn_parts) > 5 else None,
                    }
                    parsed_data["vn_info"].append(vn_info)
                break

        return parsed_data

    def get_VNI_by_VRF(self,parsed_output, vrf):
        for vn_info in parsed_output['vn_info']:
            if vn_info['vrf'] == vrf:
                vni_id = vn_info['vni']
                self.step.genStep(f"VRF associated with VNI {vni_id}: {vrf}")
                return vn_info['vni']
        return None

    def remove_VRF_from_VNI(self,session,vrf,vni_id):
        self.step.genStep(f"Removing vrf {vrf} associated with VNI {vni_id}")
        vni_cmd = ["config terminal", "interface vxlan 1", "vni %s" %vni_id, "no vrf %s" %vrf, "end"]
        for cmd in vni_cmd:
            session.execute(cmd)

    def get_VRF_Routes_Learned_on_SP(self,sp,vrfId,filter="all"):
        vrf_json = applianceGetBySp(RestURL.VRF_SEGMENTS, sp)
        vrf = vrf_json[str(vrfId)]['name']
        self.step.genStep("Fetch Routes are Learned or configured on VRF %s on appliance %s" % (vrf, sp['name']))
        routes_learned = applianceGetBySp(RestURL.VRF_SUBNETS3_ALL % vrfId, sp)
        if filter == "all":
            routes = routes_learned['subnets']['entries']
        elif filter == "evpn":
            routes = ''
        return routes_learned['subnets']['entries']

    def get_network_address(self,ip, mask):
        network = ipaddress.IPv4Network(ip + '/' + mask, strict=False)
        return network.network_address

    def verify_BGP_State_On_Switch(self, session, peerIP, state="Up",peer_state="Up", expect_peer_count=True):
        self.step.genStep("Verify BGP State on switch")
        pass_flag = 0
        # Pattern to match the BGP neighbors
        neigh_pattern = re.compile(
            r'^\s*(\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d{2}h:\d{2}m:\d{2}s)\s+(Established|Idle)\s+(Up|Down)\s*$',
            re.MULTILINE
        )
        # Pattern to match the 'Peers' line and extract the count
        peer_count_pattern = re.compile(r'Peers\s+:\s+(\d+)')

        for loop in range(0, 5):
            try:
                summary_text = session.execute('show bgp l2vpn evpn summary')
                peer_count_match = peer_count_pattern.search(summary_text)
                if peer_count_match:
                    peer_count = int(peer_count_match.group(1))

                    # Validate peer count based on expect_peer_count parameter
                    if expect_peer_count:
                        assert_true(peer_count > 0, "Peer count should be greater than 0")
                    else:
                        assert_true(peer_count == 0, "Peer count should be 0")

                    neigh_match = neigh_pattern.findall(summary_text)

                    if peer_count == 0:
                        assert_true(len(neigh_match) == 0, "Neighbor matches should be empty when peer count is 0")
                    else:
                        for match in neigh_match:
                            if match[0] == peerIP:
                                if (peer_state == "Up") and (state == "Up"):
                                    assert_true(match[5] == "Established", "BGP is not in Established state")
                                    self.step.genInfo("BGP is Established between peers")
                                elif state == "Active":
                                    assert_true(match[5] == "Active", "BGP is in ")
                                else:
                                    assert_true(match[5] == "Idle", "BGP is not in Idle state")
                                    self.step.genInfo("BGP is not Established between peers")

                                assert_true(match[6] == state, f"BGP admin state is not {state}")
                                self.step.genInfo("Admin status of switch in %s state as expected"%state)
                                pass_flag = 1
                                break
                if pass_flag:
                    break

            except AssertionError as e:
                self.step.genInfo(str(e))
                time.sleep(10)

        assert_true(pass_flag == 1, "BGP state verification failed after multiple attempts")

    def verify_BGP_EVPN_IP_VRF_Table(self,session,vrf,status="Up",enable=True):
        self.step.genStep("Verify BGP EVPN IP VRF Table - sh bgp evpn ip-vrf")
        pass_flag = 0
        ip_vrf_response = session.execute("show bgp evpn ip-vrf")
        response_lines = ip_vrf_response.splitlines()
        # Remove empty lines and strip leading/trailing whitespace
        formatted_response = [line.strip() for line in response_lines if line.strip()]
        # Join the formatted lines into a single string
        formatted_response_str = '\n'.join(formatted_response)
        print(formatted_response_str)
        pattern = r".*VRF Name\s+:\s+VNI\s+:\s+Local MAC\s+:\s+Status\s+:\s+Encaps\n\s*(\S+)\s+(\d+)\s+(\S+)\s+(\w+)\s+(\w+)"
        entries = []
        matches = re.findall(pattern, formatted_response_str)
        for match in matches:
            entry = {
                "VRF Name": match[0],
                "VNI": int(match[1]),
                "Local MAC": match[2],
                "Status": match[3],
                "Encaps": match[4]
            }
            entries.append(entry)
        for entry in entries:
            if entry['VRF Name'] == vrf and entry['Encaps'] == "VxLAN":
                assert_true(entry['Status'], status)
                pass_flag = 1
                break
        if pass_flag == 0 and enable == False:
            self.step.genInfo("As expected, VRF entry for %s vrf does not exist in ip vrf table" % vrf)
        self.step.genInfo("Verified BGP EVPN IP VRF Table")

    def verify_BGP_EVPN_RT_Table(self,session,vrfId,vrf,status="Up",enable=True):
        self.verify_BGP_EVPN_IP_VRF_Table(session, vrf, status,enable)
        self.step.genStep("Verify BGP EVPN Route Target Table - sh bgp evpn ip-vrf-rt")
        response=session.execute("show bgp evpn ip-vrf-rt")
        response_lines=response.splitlines()
        # Remove empty lines and strip leading/trailing whitespace
        formatted_response = [line.strip() for line in response_lines if line.strip()]
        # Join the formatted lines into a single string
        formatted_response_str = '\n'.join(formatted_response)
        print(formatted_response_str)
        entries = []
        pattern = r".*VRF Name\s+:\s+VRF ID\s+:\s+Route Target\s+:\s+Type\s+:\s+Status\n\s*(\S+)\s+(\d+)\s+(\S+)\s+(\w+)\s+(\w+)"
        matches = re.findall(pattern, formatted_response_str)

        for match in matches:
            entry = {
                "VRF Name": match[0],
                "VRF ID": int(match[1]),
                "Route Target": match[2],
                "Type": match[3],
                "Status": match[4]
            }
            entries.append(entry)
        pass_flag = 0
        for entry in entries:
            if entry['VRF Name'] == vrf and entry['VRF ID'] == vrfId:
                assert_true(entry['Status'],status)
                pass_flag = 1
        if pass_flag == 0 and enable == False:
            self.step.genInfo("As expected, VRF entry for %s vrf does not exist in rt table" % vrf)
        self.step.genInfo("Verified BGP EVPN Route Target Table")
        return entries

    def verify_VRF_Route_Learned_On_Switch(self,session,vrf,expected_subnet,next_hop,origin,dist,met="",learn_route=True):
        expected_subnet = self.get_network_address(expected_subnet, '24')
        expected_subnet = str(expected_subnet)+'/24'
        if met == "":
            met = self.def_metric
        self.step.genStep("verify if %s route is learned on switch %s on vrf %s" % (expected_subnet,session.session['name'], vrf))
        for i in range(0,5):
            route_output = session.execute("sh ip route vrf %s"%vrf)
            route_pattern = re.compile(
                r'^\s*(\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}/\d{1,2})\s+(\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}|-)\s+(\S+)\s+(\S+)\s+([A-Z/]+)\s+\[(\d+)/(\d+)\]\s+(\d{1,2}d:\d{1,2}h:\d{1,2}m|\d{1,2}h:\d{1,2}m:\d{1,2}s|-)\s*$',
                re.MULTILINE
            )
            routes = route_pattern.findall(route_output)
            parsed_routes = []
            pass_flag = 0

        for route in routes:
            prefix, nexthop, interface, vrf_egress, origin_type, distance, metric, age = route
            parsed_routes.append({
                "Prefix": prefix,
                "Nexthop": nexthop,
                "Interface": interface,
                "VRF(Egress)": vrf_egress,
                "Origin/Type": origin_type,
                "Distance": distance,
                "Metric": metric,
                "Age": age
            })
            if prefix == expected_subnet:
                assert_equal(nexthop,next_hop)
                assert_equal(origin_type,origin)
                #assert_equal(distance,dist)
                assert_true(metric in met)
                assert_true(learn_route,"%s Routes are learnt which was not expected"%prefix)
                pass_flag = 1
                self.step.genInfo("Route %s is learnt on switch %s on expected vrf %s" % (
                expected_subnet, session.session['name'], vrf))
                break

        if pass_flag == 0 and learn_route == False:
            self.step.genInfo("Route %s is not learnt on switch %s on vrf %s"%(expected_subnet,session.session['name'],vrf))
            pass_flag = 1
        # Print the list of parsed routes
        for route in parsed_routes:
            print(route)
        assert_true(pass_flag, "Expected Routes are not learnt on switch")

    def cleanup_overlays(self):
        self.step.genStep('Get Interface labels from GMS and push labels to appliances')
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.gmsrest.renameInterfaceLabels(exp_labels=self.exp_labels)
        self.wan_labels = self.gmsrest.getWANLabels()
        self.lan_labels = self.gmsrest.getLANLabels()
        self.gmsrest.pushLabels()

    def configACL(self, state='enable'):
        self.step.genStep("Config(%s) ACL: %s" % (state, self.acl_name))
        for sp, sess in enumerate(self.spsessions):
            for acl in self.acl_config:
                if state=='disable':
                    self.step.genStep("Remove Access-List %s from appliance %s" % (acl[0], self.sp_name[sp]))
                    sess.execute('no access-list %s %s' % (self.acl_name, acl[0]))
                else:
                    self.step.genStep("Add Access-List %s on appliance %s" % (acl[0], self.sp_name[sp]))
                    sess.execute('access-list %s %s %s matchstr %s' % (self.acl_name, acl[0], acl[2], acl[1]))
                    sess.execute('access-list %s %s comment ""' % (self.acl_name, acl[0]))
            time.sleep(5)

    def createOverlay(self):
        self.step.genStep("Delete all exist tunnels")
        deleteTunnel(self.spsessions)
        self.step.genStep("Sleep 15 seconds")
        time.sleep(15)
        self.step.genStep("Setup Overlay")
        ol = self.ol_name
        self.step.genStep("Add a new overlay '%s' in GMS Business Intent Overlays page." % ol)
        data = {
            "name": ol,
            'topology': {'topologyType': 1, 'hubs': []},
            "match": {"acl": self.acl_name},
            "useBackupOnBrownout": False,
            'crossConnect': self.overlay_cross_connect,
            'bondingPolicy': self.overlay_bonding_policy,
            'trafficClass': self.overlay_traffic_class,
            'boostTraffic': self.overlay_boost_traffic,
            "wanPorts": {"primary": [self.wan_labels['MPLS1'],self.wan_labels['MPLS2'], self.wan_labels['INET1']], "backup": []}
        }
        self.ol_id = self.gmsrest.addOverlay(data)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)
        self.step.genStep('Sleep 60 seconds')
        time.sleep(60)
        for sp, sess in enumerate(self.spsessions):
            self.step.genStep(
                "Verify overlay(count:2)/underlay(count:2) tunnels are applied by overlay on %s" % sess.hostname)
            self.verifyTunnelsUpCount(sess, max_tun=7, loops=40, interval=20)

    def verifyTunnelsUpCount(self, spsession, max_tun, loops=10, interval=10, passthroughinclude=False):
        # Verify tunnels are created and up - active
        # The number of "Up - Active" should be equal to the number of tunnels
        logging.info("Verify expected number of tunnels are created and up/active on %s." % spsession.hostname)
        enough_tunnels = False
        for j in range(loops):
            logging.info("loops: %s, executing show tunnel summary on %s" % (j, spsession.hostname))
            response = spsession.execute("show tunnel summary")
            count1 = response.count("Up - ")
            count2 = len(re.findall("passThrough_.*Up - ", response))
            if passthroughinclude:
                count = count1
                logging.info("%s tunnels are created and up/active on %s." % (count, spsession.hostname))
            else:
                count = count1 - count2
                if count > 0:
                    logging.info("%s tunnels are created and up/active except passThrough tunnels on %s." % (
                    count, spsession.hostname))
                else:
                    logging.info("0 tunnels are created and up/active %s." % spsession.hostname)
            if count >= max_tun:
                enough_tunnels = True
                break
            time.sleep(interval)
        assert_true(enough_tunnels, "Expected number of up tunnels are not setup on %s." % spsession.hostname)

    def configRolesOnSP(self, createRoles=True, clearRoles=False):
        roles_data = {}
        if createRoles:
            self.step.genInfo("Create Roles in GMS")
            # Fetch the next available role ID
            next_roleId = getGmsRestSession(GmsRestURL.ROLES_NEXTID)
            roleId = [next_roleId['nextId']]  # Start with the next available role ID
            # Generate the next set of IDs for all roles
            for _ in range(1, len(self.roles)):
                next_id = roleId[-1] + 1
                roleId.append(next_id)
            # Populate roles_data with roles and corresponding GPIDs
            for i, role in enumerate(self.roles):
                role_id_str = str(roleId[i])
                roles_data[role_id_str] = {
                    "role_str": role,
                    "gpid": self.gpId[i]
                }
        # Handle clearing roles if requested
        if clearRoles:
            roles_data = {}
            self.step.genInfo("Clear Roles in GMS")
        # Post the roles data to the GMS
        postGmsRestSession(GmsRestURL.ROLES, roles_data)

    def update_roles_on_SP(self, role, gpId=0, remove=False, change_role_name="", add_role=False):
        pass_flag = 0
        self.step.genStep("Update/Delete or Add Roles on SP")

        # Fetch current roles configuration
        roles_configured = getGmsRestSession(GmsRestURL.ROLES)
        role_present=False
        # Loop through the roles and update based on conditions
        for roleid in list(roles_configured.keys()):  # Iterate over a copy of the keys
            if roles_configured[roleid]['role_str'] == role:
                role_present=True
                if remove:
                    # Remove role if required
                    self.step.genStep(f"Remove the role {role} with gpid {roleid}")
                    roles_configured.pop(roleid)
                elif change_role_name and gpId:
                    # Update both role name and GPID if both are provided
                    self.step.genStep(f"Update the role {role} to {change_role_name} and gpId to {gpId}")
                    roles_configured[roleid]['role_str'] = change_role_name
                    roles_configured[roleid]['gpid'] = gpId
                    role = change_role_name
                elif change_role_name:
                    # Update role name while retaining the existing GPID
                    current_gpId = roles_configured[roleid]['gpid']
                    self.step.genStep(
                        f"Update the role {role} to {change_role_name}, retaining its gpId {current_gpId}")
                    roles_configured[roleid]['role_str'] = change_role_name
                    role = change_role_name
                elif gpId:
                    # Update GPID for the existing role string
                    self.step.genStep(f"Update the role {role} with gpId {gpId}")
                    roles_configured[roleid]['gpid'] = gpId

        # Add new role if requested
        if add_role:
            if not role_present:
                roles_data = {}
                next_roleId = getGmsRestSession(GmsRestURL.ROLES_NEXTID)
                roleId = str(next_roleId['nextId'])
                self.step.genStep(f"Add new role {role} with roleId {roleId} and gpId {gpId}")

                # Prepare the new role data
                roles_data[roleId] = {
                    "role_str": role,
                    "gpid": gpId
                }
                roles_configured.update(roles_data)
            else:
                self.step.genInfo("Role is already configured")
        # Post the updated roles back to the GMS
        postGmsRestSession(GmsRestURL.ROLES, roles_configured)

        self.step.genStep("Verify that the roles are updated correctly")

        # Fetch roles again to verify updates
        roles_configured = getGmsRestSession(GmsRestURL.ROLES)

        if remove:
            # Verification logic to ensure the role was removed
            for roleid in roles_configured:
                assert_true(roles_configured[roleid]['role_str'] != role,
                            f"Failed to remove role {role}. It still exists.")
            self.step.genStep(f"Verified role {role} was removed successfully.")
        else:
            # Verification logic to ensure the roles were updated correctly
            for roleid in roles_configured:
                if roles_configured[roleid]['role_str'] == role:
                    pass_flag = 1
                    self.step.genStep(
                        f"Verified role {role} is correctly configured with gpId {roles_configured[roleid]['gpid']}")
            assert_true(pass_flag == 1, f"Failed to verify role {role} after update.")

    def update_rtmap_subsh(self,sp,rtmap_name="default_rtmap_to_subsh",src_proto="all",action="permit",prefix="",
                           bgp_community="",match_ospf_tag="",set_ospf_tag="",metric="",subnet_mask="24",comment="",
                           reset=False,prio_offset=None,delete=False):
        self.step.genStep("Configure Route map to subnet share")
        rtmap_json = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT, sp)

        # Initialize rtmap_json if rtmap_name is not present
        if rtmap_name not in rtmap_json:
            self.step.genStep(f"Create new routemap {rtmap_name}")
            rtmap_json[rtmap_name] = {
                "map_type": "subshare-out",
                "prio": {}
            }

        prio = rtmap_json[rtmap_name]['prio']
        rule_found = False

        if prio_offset is None:
            # Overwrite existing rules
            for rtmap_prio, rtmap in sorted(prio.items(), key=lambda x: int(x[0])):
                if src_proto == "all" or rtmap['match']['src_proto'] == src_proto:
                    rule_found = True
                    if reset:
                        # Delete duplicate rules with higher priority for the same src_proto
                        higher_priority_rules = [int(p) for p, details in prio.items() if
                                                 details['match']['src_proto'] == rtmap['match']['src_proto'] and int(
                                                     p) > int(rtmap_prio)]
                        for p in higher_priority_rules:
                            del prio[str(p)]
                        rtmap['match'] = {"src_proto": rtmap['match']['src_proto']}
                        rtmap['set'] = {"action": "permit"}
                    else:
                        # Update existing rule
                        if rtmap['match']['src_proto'].lower() == "ospf" and match_ospf_tag:
                            rtmap['match']['ospf_tag'] = match_ospf_tag
                            rtmap['set']['ospf_tag'] = set_ospf_tag
                        elif rtmap['match']['src_proto'].lower() == "bgp" and bgp_community:
                            rtmap['match']['comm_flt'] = bgp_community
                        if prefix:
                            prefix_subnet = str(self.get_network_address(prefix, subnet_mask)) + '/24'
                            rtmap['match']['prefix'] = prefix_subnet
                        rtmap['set']['action'] = action
                        if metric:
                            rtmap['set']['metric'] = metric
                        else:
                            rtmap['set'].pop('metric', None)

                    if src_proto != "all":
                        break  # Exit loop after updating the first occurrence

        # Add new entry only if prio_offset is given or no rule is found
        if prio_offset is not None or not rule_found:
            # Determine new priority number for adding a new rule
            existing_prios = {int(prio_num) for prio_num, details in prio.items() if
                              src_proto == "all" or details['match']['src_proto'] == src_proto}
            base_prio = max(existing_prios, default=100) + 10
            new_prio_num = str(base_prio + prio_offset if prio_offset else base_prio)

            # Add or update the rule with the specified action
            prio[new_prio_num] = {
                "enabled": True,
                "gms_marked": False,
                "match": {"src_proto": src_proto}
            }
            if prefix and src_proto != "local":
                prefix_subnet = str(self.get_network_address(prefix, subnet_mask)) + '/24'
                prio[new_prio_num]['match']['prefix'] = prefix_subnet
            prio[new_prio_num]['set'] = {"action": action}
            if metric:
                prio[new_prio_num]['set']['metric'] = metric

        # Ensure there's a rule for `src_proto = "local"`
        if "local" not in [rtmap['match']['src_proto'] for rtmap in prio.values()]:
            next_prio_num_local = str(max(int(k) for k in prio.keys()) + 10)
            prio[next_prio_num_local] = {
                "enabled": True,
                "gms_marked": False,
                "match": {"src_proto": "local"},
                "set": {"action": "permit"}
            }

        # Update rtmap_json with the modified prio
        rtmap_json[rtmap_name]['prio'] = prio
        if delete:
            rtmap_json.pop(rtmap_name)
        # Post the updated rtmap_json
        response = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT, rtmap_json, sp)

        self.step.genInfo(response)

    def update_rtmap_for_vrf(self,sp,vrfId,rtmap_name="default_rtmap_to_subsh",type="rtmap_to_subshare"):
        self.step.genStep("Update routmap for the vrf")
        system_info = applianceGetBySp(RestURL.SYSTEM, sp)
        system_info['auto_subnet']['vrf'][str(vrfId)][type] = rtmap_name
        appliancePostBySp(RestURL.SYSTEM, system_info, sp)

    def update_bgp_routemap(self, sp, dir="out", type="br", src_proto="all", action="permit", prefix="",
                            subnet_mask="24",
                            match_ospf_tag="", set_bgp_community="", reset=False, prio_offset=None,
                            match_bgp_community="", bgp_lcl_pref="", metric="",
                            bgp_comm_action="", nhop_addr="", bgp_asn_prepend_cnt="",
                            bgp_community_set=""):
        self.step.genStep(f"Configure Route Redistribution for BGP {dir}bound")
        direction_url_map = {
            "out": RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT,
            "in": RestURL.REDISTRIBUTION_MAPTYPE_BGP_IN
        }
        url = direction_url_map.get(dir)
        rtmap_json = applianceGetBySp(url, sp)
        rtmap_name = f'default_rtmap_bgp_{dir}bound_{type}'

        if rtmap_name not in rtmap_json:
            rtmap_json[rtmap_name] = {
                "map_type": f"bgp-{dir}bound",
                "prio": {}
            }

        prio = rtmap_json[rtmap_name]['prio']
        rule_found = False
        prio_keys = list(prio.keys())

        for prio_key in prio_keys:
            rtmap = prio[prio_key]
            if src_proto == "all" or rtmap['match']['src_proto'] == src_proto:
                if reset:
                    del prio[prio_key]
                    continue
                rtmap['set']['action'] = action

                # Remove or update optional parameters
                if src_proto != "local":
                    if prefix:
                        rtmap['match']['prefix'] = str(self.get_network_address(prefix, subnet_mask)) + '/24'
                    else:
                        rtmap['match'].pop('prefix', None)

                    if match_ospf_tag:
                        rtmap['match']['ospf_tag'] = match_ospf_tag
                    else:
                        rtmap['match'].pop('ospf_tag', None)

                    if match_bgp_community:
                        rtmap['match']['comm_flt'] = match_bgp_community
                    else:
                        rtmap['match'].pop('comm_flt', None)

                    if set_bgp_community:
                        rtmap['set']['bgp_community'] = set_bgp_community
                    else:
                        rtmap['set'].pop('bgp_community', None)

                    if bgp_lcl_pref:
                        rtmap['set']['bgp_lcl_pref'] = bgp_lcl_pref
                    else:
                        rtmap['set'].pop('bgp_lcl_pref', None)

                    if metric:
                        rtmap['set']['bgp_med'] = metric
                    else:
                        rtmap['set'].pop('bgp_med', None)

                    if bgp_comm_action:
                        rtmap['set']['bgp_comm_action'] = bgp_comm_action
                    else:
                        rtmap['set'].pop('bgp_comm_action', None)

                    if nhop_addr:
                        rtmap['set']['nhop_addr'] = nhop_addr
                    else:
                        rtmap['set'].pop('nhop_addr', None)

                    if bgp_asn_prepend_cnt:
                        rtmap['set']['bgp_asn_prepend_cnt'] = bgp_asn_prepend_cnt
                    else:
                        rtmap['set'].pop('bgp_asn_prepend_cnt', None)

                rule_found = True

        if prio_offset is not None or not rule_found:
            max_prio = max(int(k) for k in prio.keys()) if prio else 100
            new_prio_num = str(max_prio + (prio_offset if prio_offset is not None else 10))
            new_rule = {
                "enabled": True,
                "gms_marked": False,
                "match": {"src_proto": src_proto},
                "set": {"action": action}
            }

            if src_proto != "local":
                # Handle optional parameters, adding only those provided
                if prefix:
                    new_rule['match']['prefix'] = str(self.get_network_address(prefix, subnet_mask)) + '/24'
                if match_ospf_tag:
                    new_rule['match']['ospf_tag'] = match_ospf_tag
                if match_bgp_community:
                    new_rule['match']['comm_flt'] = match_bgp_community
                if set_bgp_community:
                    new_rule['set']['bgp_community'] = set_bgp_community
                if bgp_lcl_pref:
                    new_rule['set']['bgp_lcl_pref'] = bgp_lcl_pref
                if metric:
                    new_rule['set']['bgp_med'] = metric
                if bgp_comm_action:
                    new_rule['set']['bgp_comm_action'] = bgp_comm_action
                if nhop_addr:
                    new_rule['set']['nhop_addr'] = nhop_addr
                if bgp_asn_prepend_cnt:
                    new_rule['set']['bgp_asn_prepend_cnt'] = bgp_asn_prepend_cnt

            prio[new_prio_num] = new_rule

        # Ensure local rule exists
        if "local" not in [prio[k]['match']['src_proto'] for k in prio] and dir != "in":
            next_prio_num_local = str(max(int(k) for k in prio.keys()) + 10)
            local_rule = {
                "enabled": True,
                "gms_marked": False,
                "match": {"src_proto": "local"},
                "set": {"action": "permit"}
            }
            prio[next_prio_num_local] = local_rule

        rtmap_json[rtmap_name]['prio'] = prio
        response = appliancePostBySp(url, rtmap_json, sp)
        time.sleep(5)
        self.step.genInfo(response)


    def update_rtmap_bgp(self,sp,src_proto="all",action="permit",dir="out",type="br"):
        self.step.genStep("Configure Route Redistribution for BGP %sbound"%dir)
        direction_url_map = {
            "out": RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT,
            "in": RestURL.REDISTRIBUTION_MAPTYPE_BGP_IN
        }
        url = direction_url_map.get(dir)
        rtmap_json = applianceGetBySp(url, sp)

        for rtmap in rtmap_json[f'default_rtmap_bgp_{dir}bound_{type}']['prio']:
            if src_proto == "all":
                rtmap_json[f'default_rtmap_bgp_{dir}bound_{type}']['prio'][rtmap]['set']['action'] = action
            elif rtmap_json[f'default_rtmap_bgp_{dir}bound_{type}']['prio'][rtmap]['match']['src_proto'] == src_proto:
                rtmap_json[f'default_rtmap_bgp_{dir}bound_{type}']['prio'][rtmap]['set']['action'] = action
                break
        result = appliancePostBySp(url,rtmap_json, sp)
        self.step.genInfo(result)
        time.sleep(5)


    def unconfig_bgp(self,spsession, vrfId):
        self.step.genStep("Unconfiguring BGP on SP appliance")
        commands = [
            "enable",
            "config term",
            "bgp delete segment 0",
            f"bgp delete segment {vrfId}",
            "end"
        ]
        for cmd in commands:
            spsession.execute(cmd)

    def flap_bgp_vrf_config(self, sp, vrfId):
        self.step.genStep("Flapping BGP VRF Config")
        url = RestURL.BGP_CONFIG_VRF % vrfId
        bgp_config = applianceGetBySp(url, sp)
        for state in [False, True]:
            bgp_config['enable'] = state
            appliancePostBySp(url, bgp_config, sp)
            time.sleep(5)

    def unconfig_interface(self,sw_session, vlan_intf, vlan, ip_addr, asn, vrf):
        self.step.genInfo("Unconfigure Switch")
        self.step.genStep("Unconfiguring Vlan %s and it's config on CX Switch %s"%(vlan,sw_session.session['name']))
        commands = [
            "config term",
            f"interface {vlan_intf}",
            f"no vlan access {vlan}",
            "routing",
            f"ip address {ip_addr}/24",
            "exit",
            f"no interface vlan {vlan}",
            f"no vlan {vlan}"
        ]
        for cmd in commands:
            sw_session.execute(cmd)
        self.step.genStep("Unconfiguring BGP on CX Switch %s" % sw_session.session['name'])
        orig_session_prompt = '[a-zA-Z0-9_\\-()@:~]+[$#]'
        sw_session.sendline(f'no router bgp {asn}')
        sw_session.PROMPT = "Continue (y/n)?"
        sw_session.prompt()
        sw_session.sendline('y')
        sw_session.PROMPT = orig_session_prompt
        sw_session.prompt()
        self.step.genStep("Unconfiguring VRF %s on CX Switch %s" %(vrf, sw_session.session['name']))
        sw_session.sendline(f"no vrf {vrf}")
        sw_session.PROMPT = "Continue (y/n)?"
        sw_session.prompt()
        sw_session.sendline('y')
        sw_session.PROMPT = orig_session_prompt
        sw_session.prompt()
        #sw_session.execute(f"y | no router bgp {asn}")

    def execute_interactive_command(ssh, command, prompt, response, timeout=2):
        shell = ssh.invoke_shell()
        time.sleep(1)  # Allow time for the shell to be ready

        # Send the command
        shell.send(command + '\n')
        time.sleep(timeout)

        # Capture the output and send the response if the prompt is detected
        output = ''
        while True:
            if shell.recv_ready():
                output += shell.recv(9999).decode('utf-8')
                print(output)  # Print the output (optional)
                if prompt in output:
                    shell.send(response + '\n')
                    break
            time.sleep(0.5)

        # Allow some time for the command to complete
        time.sleep(timeout)

        if shell.recv_ready():
            output += shell.recv(9999).decode('utf-8')
            print(output)  # Final command output

        return output

    def parse_bgp_l2vpn_evpn_route_type_5(self, session, prefix, vni, metric=None, localPref=None, asn=None, asn_prepend_len=0):
        expected_subnet = self.get_network_address(prefix, '24')
        output=session.execute("sh bgp l2vpn evpn route-type 5")

        # Regex pattern to capture all fields including Path with trailing characters
        route_pattern = re.compile(
            r'Route Distinguisher:\s*(\S+)\s*\(L3VNI\s*(\d+)\)\s*'
            r'(\*\>e|\*\>)\s+(\[5\]:\[0\]:\[0\]:\[24\]:\[.*?\])\s+'
            r'(\S+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(.*?)\s*(?:\n|$)',
            re.MULTILINE | re.DOTALL
        )

        # Extract route details
        routes = []
        for match in route_pattern.finditer(output):
            path_field = match.group(9).strip()  # Extract Path field and strip any surrounding whitespace
            path_values = path_field.split()  # Split the Path field to handle repeated entries
            path_len = len(path_values) - 1 if path_values[0] != '?' else 0  # Calculate the length of Path entries

            routes.append({
                'Route Distinguisher': match.group(1),
                'L3VNI': match.group(2),
                'Route Type': match.group(3),
                'Prefix': match.group(4),
                'Nexthop': match.group(5),
                'Metric': match.group(6),
                'LocPrf': match.group(7),
                'Weight': match.group(8),
                'Path': path_field.split(' ')[0],
                'Path_len': path_len
            })
        for route in routes:
            if str(expected_subnet) in route['Prefix']:
                assertions = {
                    'Metric': (metric, route['Metric']),
                    'LocPrf': (localPref, route['LocPrf']),
                    'L3VNI': (vni, route['L3VNI']),
                    'Path': (str(asn), route['Path']),
                    'Path_len': (int(asn_prepend_len)+ 1, route['Path_len'])
                }

                for key, (expected, actual) in assertions.items():
                    if expected is not None:
                        assert_equal(expected, actual, f"{key} mismatch: expected {expected}, got {actual}")

        return routes

    def sendtraffic(self,src_tg,dst_tg,dst_ip,src_ip="",src_intf="",traffic_type="ICMP",src_port="",dst_port=""):
        self.step.genStep(f"Sending {traffic_type} traffic from {src_tg.session['name']} to {dst_tg.session['name']}")
        if traffic_type=="ICMP":
            self.ping_output_file = "ping_result.txt"
            src_tg.execute("nohup ping %s | while read endlooop; do echo \"$(date): $endlooop\"; done > %s &" % (dst_ip, self.ping_output_file))

    def verify_role_in_the_flow(self,sp,src_ip,dst_ip,port="",src_role="",dst_role=""):
        self.step.genStep("Verify Role is matching as per the gpid config")
        time.sleep(90)
        flowdetails=self.getFlowDetailRest(src_ip=src_ip,dst_ip=dst_ip,sp=sp)
        assert_equal(flowdetails['User Details']['Source User Details']['Effective User Role'],src_role)
        assert_equal(flowdetails['User Details']['Destination User Details']['Effective User Role'], dst_role)

    def aborttraffic(self,sess,traffic_type="ICMP"):
        if traffic_type=="ICMP":
            cmd="pkill ping"
        sess.execute(cmd)

    def rebootAppliances(self,sess="all"):
        self.skip_errors = True
        self.step.genStep("Reboot appliance.")
        if sess == "all":
            for spsession in self.spsessions:
                spsession.execute("write memory")
                spsession.execute("reboot")
            assert_true(session.waitForAppliancesToReboot(self.spsessions, unreachableTimeout=1200, rebootTimeout=1200,
                                                          final_wait=60))
            list(map(lambda x: x.close(), self.spsessions))

        else:
            sess.execute("write memory")
            sess.execute("reboot")
            assert_true(session.waitForAppliancesToReboot([sess], unreachableTimeout=1200, rebootTimeout=1200,
                                                          final_wait=60))
            sess.close()

        for sp in self.sp_name:
            self.sps.append(ApMgmGlobals.getApplianceByIndex(sp))
        self.spsessions = [ApplianceSession(x) for x in self.sps]

    def getFlowDetailRest(self, src_ip, dst_ip, sp,port='0'):
        """
        Get flow details from rest api by specifying src/dst ip and port.
        :param src_ip:
        :param dst_ip:
        :param port:
        :param sp:
        :return:
        """

        self.step.genStep("Get flow details(src: %s, dst: %s)." % (src_ip, dst_ip))
        endtime = "5m"
        flows = applianceGetBySp(RestURL.FLOWS, sp)['flows']
        t_flow = [x for x in flows if port in [str(x[10]), str(x[17])] and src_ip == x[9] and dst_ip == x[16]]
        if t_flow == []:
            flows = applianceGetBySp(RestURL.ENDED_FLOWS % endtime, sp)['flows']
            t_flow = [x for x in flows if port in [str(x[10]), str(x[17])] and src_ip == x[9] and dst_ip == x[16]]
        details = {}
        if t_flow != []:
            flow = t_flow[0]
            raw_info = applianceGetBySp(RestURL.FLOW_DETAILS2 % (flow[0], flow[1]), sp)
            self.step.genInfo(raw_info)
            for info in raw_info:
                for tab in list(info.keys()):
                    tab = str(tab).strip()
                    details[tab] = {}
                    for sec in list(info[tab].keys()):
                        sec = str(sec).strip()
                        details[tab][sec] = {}
                        for dtl in info[tab][sec]:
                            for key in list(dtl.keys()):
                                details[tab][sec][str(key).strip()] = ' '.join(
                                    str(dtl[key]).replace('<br>', ' ').split())
            self.step.genInfo("Flow Detail Rest info: %s" % flow)
        return details

    def verifyVxLANStatus(self,sp,expected_tunnel_state="UP",expected_tunnel_type="DYNAMIC"):
        self.step.genStep("Verify if VxLAN tunnel is UP")
        vxlan_state = applianceGetBySp(RestURL.VXLAN_STATE, sp)
        # Extract the tunnel state information from the JSON
        tunnel_state_info = vxlan_state.get("tunnelState", {}).get("VXLAN Tunnel state", [])

        # Ensure there's at least one tunnel in the data
        assert_true(len(tunnel_state_info) > 0, "No tunnel state information found in the JSON.")
        # Loop through the tunnels and validate the tunnel state and type
        for tunnel in tunnel_state_info:
            actual_tunnel_state = tunnel.get("tunnel_status")
            actual_tunnel_type = tunnel.get("tunnel_type")

            # Assert that the actual tunnel state matches the expected value
            assert_true(actual_tunnel_state == expected_tunnel_state, (
                f"Tunnel state mismatch. Expected: {expected_tunnel_state}, Got: {actual_tunnel_state}"
            ))

            # Assert that the actual tunnel type matches the expected value
            assert_true(actual_tunnel_type == expected_tunnel_type, (
                f"Tunnel type mismatch. Expected: {expected_tunnel_type}, Got: {actual_tunnel_type}"
            ))
        self.step.genInfo("VxLAN tunnel is UP")

    import re

    def verify_PortAccess_Clients(self, session, client_intf, expected_role="", expected_status="Success"):
        """
        Parse CX-6300 'show port-access clients' output.
        Validate a specific interface AND return all parsed clients as a dictionary.

        Return format:
        {
            "1/1/3": [
                { "role": "...", "status": "...", "vlan": "...", "clientname": "...", ... },
                ...
            ],
            "1/1/5": [
                ...
            ]
        }
        """

        self.step.genStep("Parse all port-access clients and validate expected client")

        session.execute("enable")
        output = session.execute("show port-access clients")

        all_clients = {}  # <-- final dict to return

        # Regex for table row
        row_pattern = re.compile(
            r'^(?P<port>\S+)\s+'  # Port
            r'(?P<clientname>\S*)\s*'  # Client-name (optional)
            r'(?P<ipv4>\d+\.\d+\.\d+\.\d+)?\s*'  # IPv4 (optional)
            r'(?P<role>\S+)\s+'  # Role
            r'\(.*?\)(?P<vlan>\d+)\s+'  # VLAN
            r'(?P<flags>\S+)$'  # ma|c|-|s
        )

        results = []

        # Parse table
        for line in output.splitlines():
            line = line.strip()
            match = row_pattern.match(line)
            if match:
                entry = match.groupdict()

                # Status from flags
                flags = entry["flags"].split("|")
                status_code = flags[-1]

                status_map = {
                    "s": "Success",
                    "f": "Fail",
                    "p": "In-Progress",
                    "d": "Role-Download-Failed"
                }

                entry["status"] = status_map.get(status_code, "Unknown")

                # Add to all_clients dict
                port = entry["port"]
                if port not in all_clients:
                    all_clients[port] = []
                all_clients[port].append(entry)

                results.append(entry)

        # Validate the requested interface
        if client_intf in all_clients:
            port_entries = all_clients[client_intf]
        else:
            self.step.genInfo(f"No entries found for interface {client_intf}")
            return all_clients  # Still return parsed data

        validated = False

        # Check each client on that port
        for entry in port_entries:
            role = entry["role"]
            status = entry["status"]

            # Wrong status
            if status != expected_status:
                self.step.genInfo(
                    f"[{client_intf}] Status mismatch: expected={expected_status}, got={status}"
                )
                continue

            # Fail case: role must be empty
            if expected_status == "Fail" and role:
                self.step.genInfo(f"[{client_intf}] Role must be empty on Fail. Got={role}")
                continue

            # Success: role must match expected
            if expected_status != "Fail" and role != expected_role:
                self.step.genInfo(
                    f"[{client_intf}] Role mismatch: expected={expected_role}, got={role}"
                )
                continue

            # Match found
            self.step.genInfo(
                f"[{client_intf}] VALIDATED → Role={role}, Status={status}"
            )
            validated = True
            break

        if not validated:
            self.step.genInfo(
                f"No matching client on {client_intf} for role={expected_role}, status={expected_status}"
            )

        return all_clients

    def configure_sp_and_switch(self,sp_index, sw_index, vrf, vni, asn, remote_asn, sw_loopback_ip, vmac, vlan, vlan_intf_ip,
                                vlan_intf, subnet, expected_vni,metric=""):
        [vrfId, zoneId] = self.get_seg_zone_id(vrf, self.zone_name)
        if metric == "":
            metric=self.def_metric
        # SP Configuration
        self.config_Vxlan_On_SP(sp=self.sps[sp_index], vni=vni, seg_name=vrf)
        self.config_BGP_on_SP(sp=self.sps[sp_index], asn=asn, remote_asn=remote_asn, neighIP=sw_loopback_ip,
                              rtr_id=self.sps[sp_index]["mgmt_addr"])
        self.config_BGP_On_VRF_SP(sp=self.sps[sp_index], vrf_id=vrfId, asn=asn, rt_import=self.rd_0[0][1],
                                  rt_export=self.rd_0[0][0], rtr_id=self.sps[sp_index]["mgmt_addr"])
        self.add_static_route_SP(self.sps[sp_index], intf="lan0", network=sw_loopback_ip,
                                 nexthopIP=self.tb_params[f"SW-CX-{chr(66 + sw_index)}-{self.sw_vxlan_intf[sp_index]}"],
                                 comment="route to reach loopback intf on switch")

        # Switch Configuration
        self.step.genStep("Configuration on switch")
        self.config_Vrf_On_Switch(session=self.sw_sessions[sw_index], vrf=vrf, rd_import=self.rd_0[0][0],
                                  rd_export=self.rd_0[0][1])
        self.create_Loopback_On_Switch(session=self.sw_sessions[sw_index], loopback_ip=sw_loopback_ip, vmac=vmac)
        self.config_Evpn_On_Switch(session=self.sw_sessions[sw_index], vlan_id=vlan, vrf=vrf, vlan_intf_ip=vlan_intf_ip,
                                   vlan_intf=vlan_intf)
        self.config_VxLAN_on_Switch(session=self.sw_sessions[sw_index], vni=vni, vrf=vrf, src_ip=sw_loopback_ip)
        self.config_BGP_EVPN_on_Switch(session=self.sw_sessions[sw_index], as_no=asn,
                                       neigh_ip=self.sps_loopback_ip[sp_index], remote_as=self.sp_asn[sp_index])
        self.config_BGP_EVPN_VRF_On_Switch(session=self.sw_sessions[sw_index], vrf=vrf, as_no=asn)
        self.config_Static_Routes_On_Switch(session=self.sw_sessions[sw_index],
                                            host_nw=f'{self.sps_loopback_ip[sp_index]}/32',
                                            nexthop_ip=self.tb_params[f"ECV{chr(66 + sw_index)}-LAN0"])
        self.config_ClearPass_On_Switch(session=self.sw_sessions[sw_index], serverIP=self.serverIP)
        self.config_PortAcess_On_Switch_Intf(session=self.sw_sessions[sw_index], client_intf=vlan_intf,
                                             role=self.roles[sp_index], vlanId=vlan)

        # Verifying BGP and EVPN Routes
        self.step.genStep("Verify BGP status")
        self.verify_BGP_State_On_SP(sp=self.sps[sp_index], peerIP=sw_loopback_ip)
        self.verify_BGP_State_On_Switch(session=self.sw_sessions[sw_index], peerIP=self.sps_loopback_ip[sp_index])
        time.sleep(30)
        self.step.genStep("Verify BGP EVPN learned Routes")
        self.verify_EVPN_Routes_learned_On_SP(sp=self.sps[sp_index], vrfId=vrfId, expected_subnet=subnet,
                                              learned_from=sw_loopback_ip, expected_vni=expected_vni,metric=metric)
        self.verify_BGP_EVPN_RT_Table(session=self.spsessions[sp_index], vrfId=vrfId, vrf=vrf, status="Up")

    def tearDown(self):
        self.configRolesOnSP(clearRoles=True)
        self.cleanup_overlays()
        self.delete_zones()
        # Combine all switch configurations into a list of tuples
        switches = [
            (self.sw0_vrf, self.zone_name, self.spsessions[0], self.sw_sessions[0], self.sw0_vlan_intf, self.sw0_vlan,
             self.sw0_vlan_intf_ip, self.sw_asn[0], self.roles, self.gpId),
            (self.sw1_vrf, self.zone_name, self.spsessions[1], self.sw_sessions[1], self.sw1_vlan_intf, self.sw1_vlan,
             self.sw1_vlan_intf_ip, self.sw_asn[1], self.roles, self.gpId),
            (self.sw2_vrf, self.zone_name, self.spsessions[2], self.sw_sessions[2], self.sw2_vlan_intf, self.sw2_vlan,
             self.sw2_vlan_intf_ip, self.sw_asn[2], self.roles, self.gpId),
            (self.sw3_vrf, self.zone_name, self.spsessions[3], self.sw_sessions[3], self.sw3_vlan_intf, self.sw3_vlan,
             self.sw3_vlan_intf_ip, self.sw_asn[3], self.roles, self.gpId)
        ]

        # Loop over the configurations
        for i, (vrf_list, zone, spsession, sw_session, vlan_intf_list, vlan_list, vlan_intf_ip, asn, roles, gpId) in enumerate(switches):
            for vrf, vlan_intf, vlan, intf_ip in zip(vrf_list, vlan_intf_list, vlan_list, vlan_intf_ip):
                self.vrfId, self.zoneId = self.get_seg_zone_id(vrf, zone)
                self.unconfig_bgp(spsession, self.vrfId)
                self.unconfig_interface(sw_session, vlan_intf, vlan, intf_ip, asn, vrf)
            for role, gp_id in zip(roles, gpId):
                self.clear_Roles_on_Switch(session=sw_session, role=role)
        self.clearAllVRInfo(self.sws)
        self.aborttraffic(sess=self.tgs[0]['tgsess'])
        self.aborttraffic(sess=self.tgs[1]['tgsess'])