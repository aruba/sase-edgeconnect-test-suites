import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.gmsrestsession import *

pytestmark = [
    pytest.mark.system_test_scale_automation,
    pytest.mark.test_system_automation_scale_inbound_port_forwarding
]
class TestSystemTestAutomationScaleInboundPortForwarding(SystemVxoaSystemTestAutomationTemp,TestCase):
    """
    VXOA-61439

    Test case to scale max supported 100 inbound port forwarding rules per appliance
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.step.genStep("Started Initial setup")
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        # self.vrf_count= int(os.environ["VRF_COUNT"])
        # logger.info(self.vrf_count)
        self.vrf_count = 20
        self.segments_list = ["vrf" + str(x) for x in range(1, self.vrf_count + 1)]
        self.sub_interfces = [["lan0." + str(x) for x in range(1, 26)], ["lan1." + str(x) for x in range(1, 26)],
                              ["lan2." + str(x) for x in range(1, 26)], ["lan3." + str(x) for x in range(1, 26)],
                              ["lan4." + str(x) for x in range(1, 26)], ["lan5." + str(x) for x in range(1, 4)]]
        self.tg_sub_interfces = [["eth1." + str(x) for x in range(1, 26)], ["eth1." + str(x) for x in range(26, 51)],
                                 ["eth1." + str(x) for x in range(51, 76)], ["eth1." + str(x) for x in range(76, 101)],
                                 ["eth1." + str(x) for x in range(101, 126)],
                                 ["eth1." + str(x) for x in range(126, 129)]]
        self.ecva_subnets = [(lab_credentials.get('ip_2058')), (lab_credentials.get('ip_2059'))]
        self.ecvb_subnets = [(lab_credentials.get('ip_2063')), (lab_credentials.get('ip_2064'))]
        self.wanem_subnets = [(lab_credentials.get('ip_2060')), (lab_credentials.get('ip_2062'))]
        self.zone_list = ["zone" + str(x) for x in range(1, self.vrf_count + 1)]
        self.gmsrest = GmsRest()
        self.sps_name = self.drive_data['appliance']
        self.sp1 = ApMgmGlobals.getApplianceByIndex(self.drive_data['appliance'][0])
        self.sp1_ses = ApplianceSession(self.sp1)
        self.sp2 = ApMgmGlobals.getApplianceByIndex(self.drive_data['appliance'][1])
        self.sp2_ses = ApplianceSession(self.sp2)
        self.spsessions = [self.sp1_ses, self.sp2_ses]
        self.sps = [self.sp1, self.sp2]
        self.netpk1 = self.gmsrest.getAppliancesNepk(self.sp1['name'])
        self.netpk2 = self.gmsrest.getAppliancesNepk(self.sp2['name'])
        self.nepks = [self.netpk1, self.netpk2]
        self.tga_ses = []
        self.tgb_ses = []

        self.wanem_ses = createWanemCliSession(0)
        self.overlays1 = ["overlay" + str(x) for x in range(1, 8)]
        logger.info(self.vrf_count)
        if self.vrf_count <= 25:
            self.tg_sub_interface_list = self.tg_sub_interfces[:1]
            self.ec_sub_interface_list = self.sub_interfces[:1]
            self.tgas = self.drive_data['tga'][:1]
            self.tgbs = self.drive_data['tgb'][:1]
            self.overlays = self.overlays1[:1]
            logger.info(self.tgas)
        elif self.vrf_count <= 50:
            self.tg_sub_interface_list = self.tg_sub_interfces[:2]
            self.ec_sub_interface_list = self.sub_interfces[:2]
            self.tgas = self.drive_data['tga'][:2]
            self.tgbs = self.drive_data['tgb'][:2]
            self.overlays = self.overlays1[:2]
        elif self.vrf_count <= 75:
            self.tg_sub_interface_list = self.tg_sub_interfces[:3]
            self.ec_sub_interface_list = self.sub_interfces[:3]
            self.tgas = self.drive_data['tga'][:3]
            self.tgbs = self.drive_data['tgb'][:3]
            self.overlays = self.overlays1[:3]
        elif self.vrf_count <= 100:
            self.tg_sub_interface_list = self.tg_sub_interfces[:4]
            self.ec_sub_interface_list = self.sub_interfces[:4]
            self.tgas = self.drive_data['tga'][:4]
            self.tgbs = self.drive_data['tgb'][:4]
            self.overlays = self.overlays1[:4]
        elif self.vrf_count <= 125:
            self.tg_sub_interface_list = self.tg_sub_interfces[:5]
            self.ec_sub_interface_list = self.sub_interfces[:5]
            self.tgas = self.drive_data['tga'][:5]
            self.tgbs = self.drive_data['tgb'][:5]
            self.overlays = self.overlays1[:5]
        else:
            self.tg_sub_interface_list = self.tg_sub_interfces
            self.ec_sub_interface_list = self.sub_interfces
            self.tgas = self.drive_data['tga']
            self.tgbs = self.drive_data['tgb']
            self.overlays = self.overlays1

        for tg in self.tgas:
            ses = createSpecificTgInfos([tg])
            self.tga_ses.append(ses[0]['tgsess'])
        for tg in self.tgbs:
            ses = createSpecificTgInfos([tg])
            self.tgb_ses.append(ses[0]['tgsess'])

        self.all_src_sess = []
        self.all_dst_sess = []
        self.all_src_sess.extend(self.tga_ses)
        self.all_dst_sess.extend(self.tgb_ses)

        self.ecva_sub_ip = self.get_usable_ip_list(self.ecva_subnets)
        self.ecvb_sub_ip = self.get_usable_ip_list(self.ecvb_subnets)
        self.wanem_sub_ip = self.get_usable_ip_list(self.wanem_subnets)
        with open(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/ecva_deployment.json") as f:
            data = f.read()
        self.eca_dep_data = json.loads(data)
        with open(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/ecvb_deployment.json") as f:
            data = f.read()
        self.ecb_dep_data = json.loads(data)
        self.vrf_id_list = {}
        self.vrf_zone_id = {}
        self.spsessions2 = [ApplianceSession(x) for x in self.sps]
        self.beyond900 = compareApplianceVersion(self.spsessions2[0], '9.0.0')
        #self.init()
        # self.tgs = createAllTgInfos()

    def test_systest_scale_inbound_port_forwarding(self):
        self.step.genStep("Test case to scale max supported 100 inbound port forwarding entries")
        self.config_wanem_int(self.vrf_count, self.wanem_sub_ip, self.wanem_ses, action="del")
        self.enable_vrf()
        self.add_segments(self.segments_list)
        time.sleep(120)
        self.vrf_id_list = self.get_all_segment_id()
        self.vrf_zone_id=self.get_zone_id_vrf()
        logger.info(self.vrf_id_list)
        configured_id=self.get_app_seg_list(self.spsessions[0])
        assert_equal(configured_id,self.vrf_count+1)
        self.enableSubnetSharing_vrf(sps=self.sps)
        time.sleep(60)
        self.createBIO_vrf_scale(name=self.overlays[0],fallback="1")
        self.applyBIO(BIO=self.overlays[0],sps=self.sps)
        self.config_wanem_int(self.vrf_count,self.wanem_sub_ip,self.wanem_ses,action="add")
        self.config_intra_tg_routes(self.tg_sub_interface_list,self.ecva_sub_ip,self.wanem_sub_ip,self.tga_ses)
        self.config_intra_tg_routes(self.tg_sub_interface_list,self.wanem_sub_ip,self.ecva_sub_ip, [self.wanem_ses])
        self.config_sp_wan_subint(self.wanem_sub_ip, self.sp1)
        time.sleep(30)
        self.config_sp_vrf(self.ec_sub_interface_list, self.ecva_sub_ip, self.sp1)
        self.add_port_forward(self.wanem_sub_ip,self.ecva_sub_ip,self.netpk1)
        self.add_security_policies_inbound()
        #time.sleep(60)
        time.sleep(120)
        self.send_and_verify_flows(self.wanem_sub_ip,self.ecva_sub_ip,self.wanem_ses)



    def config_sp_wan_subint(self,ecv_sub_ip,sp):
        self.step.genStep("Configuring vlan interfaces in wan side ec's deployment page")
        self.output = applianceGetBySp(RestURL.DEPLOYMENT,sp)
        pointer = 1
        vlan = 1
        for rtr,i in enumerate(self.output["modeIfs"]):
                if vlan <= self.vrf_count and i['ifName'] == "wan0":
                    for i in range(self.vrf_count):
                        new={'comment': '', 'harden': 3, 'zone': 0, 'maxBW': {"outbound":4000}, 'wanNexthop': ecv_sub_ip[pointer-1], 'ip': ecv_sub_ip[pointer], 'mask': 30, 'lanSide': False, 'wanSide': True, 'vrf': 0, 'behindNAT': 'none', 'dhcp': False,'label': '','vlan':vlan}
                        self.output["modeIfs"][rtr]["applianceIPs"].append(new)
                        vlan = vlan + 1
                        pointer = pointer + 2
                else:
                    continue
        #self.step.genInfo(self.output)
        appliancePostBySp(RestURL.DEPLOYMENT, self.output,sp)
        self.output1 = applianceGetBySp(RestURL.DEPLOYMENT,sp)
        #self.step.genInfo("Deployment data after configuring vlan interfaces")
        #self.step.genInfo(self.output1)


    def config_wanem_int(self,int_count,wanem_sub_ip,wan_ses,action="add"):
        self.step.genStep("Configuring vlan interfaces in wanem eth1")
        pointer = 0
        vlan = 1
        for i in range(int_count):
            if action=="add":
                cmd="ip link add link eth1 name eth1.%s type vlan id %s"%(str(vlan),str(vlan))
                cmd1 = (" ifconfig eth1.%s %s netmask 255.255.255.252") % (str(vlan), wanem_sub_ip[pointer])
            elif action=="del":
                cmd="ip link del link eth1 name %s type vlan id %s"%(str(vlan),str(vlan))
                cmd1 = (" ifconfig %s %s netmask 255.255.255.252") % (str(vlan), wanem_sub_ip[pointer])
            #self.step.genInfo(cmd)
            wan_ses.execute(cmd)
            #self.step.genInfo(cmd1)
            wan_ses.execute(cmd1)
            pointer = pointer + 2
            vlan = vlan + 1


    def add_port_forward(self,wanem_ip,ecva_sub_ip,nepk):
        udp_src=500
        udp_dst=600
        tcp_src=705
        tcp_dst=810
        self.step.genStep("Adding port forwarding rules in GMS on appliance A")
        data=[]
        #url="appliance/rest/"+nepk+"/portForwarding2"
        url = "appliance/rest?nePk=" + nepk + "&url=/portForwarding2"
        vlan=1
        pointer=0
        #for i in range(1,21):
        for i in range(1, self.vrf_count + 1):
            subnet = str(int(wanem_ip[pointer].split(".")[-1]) - 1)
            first_oct = ".".join(wanem_ip[pointer].split(".")[:3])
            vrf_id = self.vrf_id_list["vrf" + str(vlan)]
            new={"srcSubnet": first_oct+"."+subnet+"/30","destSubnet": first_oct+"."+subnet+"/30","destPort": "0","protocol": "icmp","targetIp": ecva_sub_ip[pointer],"targetPort": "0","comment": "","srcIf": "", "vrf_id": vrf_id}
            new1={"srcSubnet": first_oct+"."+subnet+"/30","destSubnet": first_oct+"."+subnet+"/30","destPort": str(tcp_dst),"protocol": "tcp","targetIp": ecva_sub_ip[pointer],"targetPort": str(tcp_src),"comment": "","srcIf": "", "vrf_id": vrf_id}
            new2={"srcSubnet": first_oct+"."+subnet+"/30","destSubnet": first_oct+"."+subnet + "/30","destPort": str(udp_dst), "protocol": "udp", "targetIp": ecva_sub_ip[pointer], "targetPort": str(udp_src),"comment": "", "srcIf": "", "vrf_id": vrf_id}
            new3 = {"srcSubnet": first_oct + "." + subnet + "/30", "destSubnet": first_oct + "." + subnet + "/30",
                    "destPort": str(tcp_dst+1), "protocol": "tcp", "targetIp": ecva_sub_ip[pointer],
                    "targetPort": str(tcp_src+1), "comment": "", "srcIf": "", "vrf_id": vrf_id}
            new4= {"srcSubnet": first_oct + "." + subnet + "/30", "destSubnet": first_oct + "." + subnet + "/30",
                    "destPort": str(udp_dst+1), "protocol": "udp", "targetIp": ecva_sub_ip[pointer],
                    "targetPort": str(udp_src+1), "comment": "", "srcIf": "", "vrf_id": vrf_id}

            data.append(new)
            data.append(new1)
            data.append(new2)
            data.append(new3)
            data.append(new4)

            vlan=vlan+1
            pointer=pointer+2
            udp_src=udp_src+2
            udp_dst=udp_dst+2
            tcp_src=tcp_src+2
            tcp_dst=tcp_dst+2
        #self.step.genInfo(data)
        postGmsRestSession(tail_url=url, post_data=data)


    def add_security_policies_inbound(self):
        self.step.genStep("Adding Inbound security policies")
        data={}
        data["data"]={}
        data["settings"]={ "map1": { "logging": { "imp_fw_drop": "2"}}}
        data["option"]={"merge": False,"templateApply": False}
        for j in range(1,self.vrf_count+1):
            vrf_id2 = str(self.vrf_id_list["vrf" + str(j)])
            zone_id2 = str(self.vrf_zone_id[str(self.vrf_id_list["vrf" + str(j)])]["0"]["id"])
            data["data"]["map1"]={"0_"+zone_id2: {'prio': {'65535': {'comment': '', 'misc': {'logging_priority': 0, 'logging': 'disable', 'rule': 'enable'}, 'set': {'action': 'deny'}, 'gms_marked': True, 'match': {}}, '20000': {'comment': '', 'misc': {'logging_priority': 0, 'logging': 'disable', 'rule': 'enable'}, 'set': {'action': 'allow'}, 'gms_marked': True, 'match': {}}}}}
            #self.step.genInfo(data)
            #postGmsRestSession(tail_url="vrf/config/securityPolicies/0_"+vrf_id2, post_data=data)
            postGmsRestSession(tail_url="vrf/config/securityPolicies?map=0_"+vrf_id2, post_data=data)

        for j in range(1,self.vrf_count+1):
            vrf_id2 = str(self.vrf_id_list["vrf" + str(j)])
            zone_id2 = str(self.vrf_zone_id[str(self.vrf_id_list["vrf" + str(j)])]["0"]["id"])
            data["data"]["map1"]={zone_id2+"_0": {'prio': {'65535': {'comment': '', 'misc': {'logging_priority': 0, 'logging': 'disable', 'rule': 'enable'}, 'set': {'action': 'deny'}, 'gms_marked': True, 'match': {}}, '20000': {'comment': '', 'misc': {'logging_priority': 0, 'logging': 'disable', 'rule': 'enable'}, 'set': {'action': 'allow'}, 'gms_marked': True, 'match': {}}}}}
            #self.step.genInfo(data)
            #postGmsRestSession(tail_url="vrf/config/securityPolicies/"+vrf_id2+"_0", post_data=data)
            postGmsRestSession(tail_url="vrf/config/securityPolicies?map="+vrf_id2+"_0", post_data=data)

    def send_and_verify_flows(self,wanem_ip,ecva_ip,wanem):
        self.step.genStep("Send ping and verify NAT and original ip field in flows")
        #udp_src=500
        #udp_dst=600
        #tcp_src=705
        #tcp_dst=810
        udp_src = 600
        udp_dst = 500
        tcp_src = 810
        tcp_dst = 705
        tcp_bind_internal_port = 900
        udp_bind_internal_port = 1000
        pointer=1
        #for i in range(1,21):
        for i in range(1, self.vrf_count+1):
            if i<=24:
                tgses=self.tga_ses[0]
            else:
                tgses = self.tga_ses[1]
            ##self.spsessions[0].execute("active-flows reset-all")
            self.send_ping_or_tcp_or_udp(dst_ip=wanem_ip[pointer],tga=wanem,proto="icmp")
            output=self.GetFlowWithVrfId1(netpk=self.netpk1,src=wanem_ip[pointer-1],dst=ecva_ip[pointer-1],protocol="icmp")
            match_acl = [x for x in [x for x in output if "NAT" in x][0]["NAT"]["WAN DNAT"] if "NAT IP" in x]
            #self.step.genInfo("expected:"+wanem_ip[pointer+1]+" Actual:"+match_acl[0]["NAT IP"])
            #logger.info(match_acl)
            assert_equal(wanem_ip[pointer],match_acl[0]["NAT IP"])
            match_acl = [x for x in [x for x in output if "NAT" in x][0]["NAT"]["WAN DNAT"] if "Original IP" in x]
            #self.step.genInfo("expected:" + ecva_ip[pointer] + " Actual:" + match_acl[0]["Original IP"])
            assert_equal(ecva_ip[pointer-1],match_acl[0]["Original IP"])
            match_acl = [x for x in [x for x in output if "General" in x][0]["General"]["Segments"] if "Dest Segment" in x]
            #self.step.genInfo("expected:" + "vrf"+str(i+1) + " Actual:" + match_acl[0]["Dest Segment"])
            assert_equal("vrf"+str(i)+" ("+self.vrf_id_list["vrf" + str(i)]+")",match_acl[0]["Dest Segment"])
            self.send_ping_or_tcp_or_udp(dst_ip=wanem_ip[pointer], tga=wanem, proto="tcp",tgb=tgses,src_ip=wanem_ip[pointer-1],src_port=str(tcp_src),dst_port=str(tcp_dst),bind_port=tcp_bind_internal_port)
            self.send_ping_or_tcp_or_udp(dst_ip=wanem_ip[pointer], tga=wanem, proto="udp",tgb=tgses,src_ip=wanem_ip[pointer-1],src_port=str(udp_src),dst_port=str(udp_dst), bind_port=udp_bind_internal_port)
            self.send_ping_or_tcp_or_udp(dst_ip=wanem_ip[pointer], tga=wanem, proto="tcp",tgb=tgses,src_ip=wanem_ip[pointer-1],src_port=str(tcp_src+1),dst_port=str(tcp_dst+1), bind_port=tcp_bind_internal_port + 1)
            self.send_ping_or_tcp_or_udp(dst_ip=wanem_ip[pointer], tga=wanem, proto="udp",tgb=tgses,src_ip=wanem_ip[pointer-1],src_port=str(udp_src+1),dst_port=str(udp_dst+1), bind_port=udp_bind_internal_port + 1)
            time.sleep(10)
            #output=self.GetFlowWithVrfId1(netpk=self.netpk1,src=wanem_ip[pointer-1],dst=ecva_ip[pointer-1],protocol="tcp",port1=str(tcp_src),port2=str(tcp_src))
            output=self.GetFlowWithVrfId1(netpk=self.netpk1,src=wanem_ip[pointer-1],dst=ecva_ip[pointer-1],protocol="tcp",port1=str(tcp_bind_internal_port),port2=str(tcp_src))
            logger.info(output)
            out=[x for x in output if "NAT" in x]
            logger.info(out)
            match_acl = [x for x in [x for x in output if "NAT" in x][0]["NAT"]["WAN DNAT"] if "NAT IP" in x]
            logger.info(match_acl)
            self.step.genInfo("expected:"+wanem_ip[pointer]+" Actual:"+match_acl[0]["NAT IP"])
            assert_true(wanem_ip[pointer] in match_acl[0]["NAT IP"])
            match_acl = [x for x in [x for x in output if "NAT" in x][0]["NAT"]["WAN DNAT"] if "Original IP" in x]
            self.step.genInfo("expected:" + ecva_ip[pointer-1] + " Actual:" + match_acl[0]["Original IP"])
            assert_true(ecva_ip[pointer-1] in match_acl[0]["Original IP"])
            match_acl = [x for x in [x for x in output if "General" in x][0]["General"]["Segments"] if "Dest Segment" in x]
            self.step.genInfo("expected:" + "vrf"+str(i) + " Actual:" + match_acl[0]["Dest Segment"])
            assert_equal("vrf" + str(i) + " (" + self.vrf_id_list["vrf" + str(i)] + ")", match_acl[0]["Dest Segment"])
            #output=self.GetFlowWithVrfId1(netpk=self.netpk1,src=wanem_ip[pointer-1],dst=ecva_ip[pointer-1],protocol="udp",port1=str(udp_src),port2=str(udp_src))
            output=self.GetFlowWithVrfId1(netpk=self.netpk1,src=wanem_ip[pointer-1],dst=ecva_ip[pointer-1],protocol="udp",port1=str(udp_bind_internal_port),port2=str(udp_src))
            match_acl = [x for x in [x for x in output if "NAT" in x][0]["NAT"]["WAN DNAT"] if "NAT IP" in x]
            self.step.genInfo("expected:"+wanem_ip[pointer]+" Actual:"+match_acl[0]["NAT IP"])
            assert_true(wanem_ip[pointer] in match_acl[0]["NAT IP"])
            match_acl = [x for x in [x for x in output if "NAT" in x][0]["NAT"]["WAN DNAT"] if "Original IP" in x]
            self.step.genInfo("expected:" + ecva_ip[pointer-1] + " Actual:" + match_acl[0]["Original IP"])
            assert_true(ecva_ip[pointer-1] in match_acl[0]["Original IP"])
            match_acl = [x for x in [x for x in output if "General" in x][0]["General"]["Segments"] if "Dest Segment" in x]
            self.step.genInfo("expected:" + "vrf"+str(i) + " Actual:" + match_acl[0]["Dest Segment"])
            assert_equal("vrf" + str(i) + " (" + self.vrf_id_list["vrf" + str(i)] + ")", match_acl[0]["Dest Segment"])

            pointer=pointer+2
            udp_src=udp_src+2
            udp_dst=udp_dst+2
            tcp_src=tcp_src+2
            tcp_dst=tcp_dst+2
            udp_bind_internal_port = udp_bind_internal_port + 2
            tcp_bind_internal_port = tcp_bind_internal_port + 2
        #self.step.genInfo("ping sent")
        # time.sleep(100)
        # pointer = 0
        # for i in range(1,21):
        #     output=self.GetFlowWithVrfId1(netpk=self.netpk1,src=wanem_ip[pointer],dst=ecva_ip[pointer],protocol="icmp",uptime="anytime")
        #     match_acl = filter(lambda x: "NAT IP" in x,filter(lambda x: "NAT" in x, output)[0]["NAT"]["WAN DNAT"])
        #     #self.step.genInfo("expected:"+wanem_ip[pointer+1]+" Actual:"+match_acl[0]["NAT IP"])
        #     assert_true(wanem_ip[pointer+1] in match_acl[0]["NAT IP"])
        #     match_acl = filter(lambda x: "Original IP" in x, filter(lambda x: "NAT" in x, output)[0]["NAT"]["WAN DNAT"])
        #     #self.step.genInfo("expected:" + ecva_ip[pointer] + " Actual:" + match_acl[0]["Original IP"])
        #     assert_true(ecva_ip[pointer] in match_acl[0]["Original IP"])
        #     match_acl = filter(lambda x: "Dest Segment" in x, filter(lambda x: "General" in x, output)[0]["General"]["Segments"])
        #     #self.step.genInfo("expected:" + "vrf"+str(i+1) + " Actual:" + match_acl[0]["Dest Segment"])
        #     assert_true("vrf"+str(i) in match_acl[0]["Dest Segment"])
        #     pointer=pointer+2

        # udp_src=500
        # udp_dst=600
        # tcp_src=705
        # tcp_dst=810
        # for i in range(1,21):
        #     output=self.GetFlowWithVrfId1(netpk=self.netpk1,src=wanem_ip[pointer],dst=ecva_ip[pointer],protocol="tcp",uptime="anytime",port1=str(tcp_src),port2=str(tcp_src))
        #     match_acl = filter(lambda x: "NAT IP" in x,filter(lambda x: "NAT" in x, output)[0]["NAT"]["WAN DNAT"])
        #     self.step.genInfo("expected:"+wanem_ip[pointer+1]+" Actual:"+match_acl[0]["NAT IP"])
        #     assert_true(wanem_ip[pointer+1] in match_acl[0]["NAT IP"])
        #     match_acl = filter(lambda x: "Original IP" in x, filter(lambda x: "NAT" in x, output)[0]["NAT"]["WAN DNAT"])
        #     self.step.genInfo("expected:" + ecva_ip[pointer] + " Actual:" + match_acl[0]["Original IP"])
        #     assert_true(ecva_ip[pointer] in match_acl[0]["Original IP"])
        #     match_acl = filter(lambda x: "Dest Segment" in x, filter(lambda x: "General" in x, output)[0]["General"]["Segments"])
        #     self.step.genInfo("expected:" + "vrf"+str(i+1) + " Actual:" + match_acl[0]["Dest Segment"])
        #     assert_true("vrf"+str(i) in match_acl[0]["Dest Segment"])
        #     output=self.GetFlowWithVrfId1(netpk=self.netpk1,src=wanem_ip[pointer],dst=ecva_ip[pointer],protocol="udp",uptime="anytime",port1=str(udp_src),port2=str(udp_src))
        #     match_acl = filter(lambda x: "NAT IP" in x,filter(lambda x: "NAT" in x, output)[0]["NAT"]["WAN DNAT"])
        #     self.step.genInfo("expected:"+wanem_ip[pointer+1]+" Actual:"+match_acl[0]["NAT IP"])
        #     assert_true(wanem_ip[pointer+1] in match_acl[0]["NAT IP"])
        #     match_acl = filter(lambda x: "Original IP" in x, filter(lambda x: "NAT" in x, output)[0]["NAT"]["WAN DNAT"])
        #     self.step.genInfo("expected:" + ecva_ip[pointer] + " Actual:" + match_acl[0]["Original IP"])
        #     assert_true(ecva_ip[pointer] in match_acl[0]["Original IP"])
        #     match_acl = filter(lambda x: "Dest Segment" in x, filter(lambda x: "General" in x, output)[0]["General"]["Segments"])
        #     self.step.genInfo("expected:" + "vrf"+str(i+1) + " Actual:" + match_acl[0]["Dest Segment"])
        #     assert_true("vrf"+str(i) in match_acl[0]["Dest Segment"])
        #     pointer=pointer+2
        #     udp_src=udp_src+1
        #     udp_dst=udp_dst+1
        #     tcp_src=tcp_src+1
        #     tcp_dst=tcp_dst+1

    def send_ping_or_tcp_or_udp(self,src_ip=None,dst_ip=None,tga=None,tgb=None,proto=None,dst_port=None,src_port=None, bind_port=None):
        self.step.genStep("Send ping/tcp/udp traffic")
        if proto == "tcp":
            cmd1 = "iperf -s -p %s &" % (dst_port)
            self.step.genStep(cmd1)
            tgb.execute(cmd1)
            time.sleep(5)
            cmd = "iperf -c %s -p %s -B %s:%s -t 1500 &"%(dst_ip, src_port, src_ip, bind_port)
            self.step.genStep(cmd)
            tga.execute(cmd)
        elif proto == "udp":
            cmd1 = "iperf -s -u -p %s &" % (dst_port)
            self.step.genStep(cmd1)
            tgb.execute(cmd1)
            time.sleep(5)
            cmd = "iperf -c %s -u -p %s -B %s:%s -t 1500 &" % (dst_ip, src_port, src_ip, bind_port)
            tga.execute(cmd)
            self.step.genStep(cmd)
        elif proto == "icmp":
            cmd="ping %s &"%(dst_ip)
            tga.execute(cmd)
            self.step.genStep(cmd)


    def tearDown(self):
        try:
            self.config_wanem_int(self.vrf_count, self.wanem_sub_ip, self.wanem_ses, action="del")
            #url = "appliance/rest/" + self.netpk1 + "/portForwarding2"
            url = "appliance/rest?nePk=" + self.netpk1 + "&url=/portForwarding2"
            postGmsRestSession(tail_url=url, post_data=[])
            self.step.genStep("TearDown started")
            self.step.genStep("Abort traffic in tg's")
            for tg in self.tga_ses:
                self.ping_iperf_abort(src_tg=tg)
            for tg in self.tgb_ses:
                self.ping_iperf_abort(src_tg=tg)
            self.step.genStep("Delete vlan interfaces in tg's")
            self.config_tg_int(self.tg_sub_interface_list, self.ecva_sub_ip,self.tga_ses, action="del")
            self.config_tg_int(self.tg_sub_interface_list, self.ecvb_sub_ip,self.tgb_ses, action="del")
            self.step.genStep("Reset flows in appliances")
            self.spsessions[0].execute("active-flows reset-all")
            self.spsessions[1].execute("active-flows reset-all")
            self.delete_vrf_segments()
            self.disable_vrf()
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            self.del_acl()
            self.step.genStep("Restore Deployment page configuration in EC")
            appliancePostBySp(RestURL.DEPLOYMENT, self.eca_dep_data, self.sp1)
            appliancePostBySp(RestURL.DEPLOYMENT, self.ecb_dep_data, self.sp2)
            self.reboot_appliances()
            self.after()
            self.step.genStep("Close all sessions")
            for src_sess in self.all_src_sess:
                src_sess.close()
            for dst_sess in self.all_dst_sess:
                dst_sess.close()
            list(map(lambda x: x.execute("write memory"), self.spsessions))
            list(map(lambda x: x.close(), self.spsessions))
            #logger.info("closing sp session done")
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
