import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.gmsrestsession import *

pytestmark = [
    pytest.mark.system_test_scale_automation,
    pytest.mark.test_system_automation_scale_security_policies,
    pytest.mark.skip()
]
class TestSystemTestAutomationScaleSecurityPolicies(SystemVxoaSystemTestAutomationTemp,TestCase):
    """
    VXOA-61437:
    Testcase to add max no of supported 6000 security policies per appliance and verify flows
    """


    def test_systest_enable_security_policies(self):
        self.step.genStep("Test case to scale max no of supported security policies")
        self.enable_vrf()
        self.add_segments(self.segments_list)
        self.add_zones(zones=self.zone_list)
        time.sleep(120)
        self.vrf_id_list = self.get_all_segment_id()
        configured_id=self.get_app_seg_list(self.spsessions[0])
        assert_equal(configured_id,self.vrf_count+1)
        self.enableSubnetSharing_vrf(sps=self.sps)
        time.sleep(60)
        self.vrf_zone_id = self.get_zone_id_vrf()
        self.config_sp_vrf(self.ec_sub_interface_list,self.ecva_sub_ip, self.sp1,add_zone='yes')
        self.config_sp_vrf(self.ec_sub_interface_list,self.ecvb_sub_ip,self.sp2,add_zone='yes')
        self.createBIO_vrf_scale(name=self.overlays[0])
        self.applyBIO(BIO=self.overlays[0],sps=self.sps)
        time.sleep(60)
        self.step.genStep("Add DNAT rules")
        self.add_dnat_rules()
        self.step.genStep("security policies for inter vrf communication")
        self.add_security_policies()
        self.step.genStep("add static routes in tg's")
        self.config_tg_int(self.tg_sub_interface_list, self.ecva_sub_ip,self.tga_ses, action="add")
        self.config_tg_int(self.tg_sub_interface_list, self.ecvb_sub_ip,self.tgb_ses, action="add")
        self.add_tg_dnat_routes(self.tga_ses,self.ecva_sub_ip, self.ecvb_sub_ip)
        self.add_tg_dnat_routes(self.tgb_ses, self.ecvb_sub_ip, self.ecva_sub_ip)
        time.sleep(60)
        self.step.genStep("send and verify flows from tga to tgb side in appliance A")
        self.send_verify_tga_tgb_flow(self.tga_ses, self.ecva_sub_ip, self.ecvb_sub_ip, self.netpk1)
        self.send_verify_tga_tga_flow(self.tg_sub_interface_list,self.tga_ses,self.ecva_sub_ip,self.netpk1)
        self.step.genStep("send and verify flows from tgb to tga side in appliance A")
        self.send_verify_tga_tgb_flow(self.tgb_ses, self.ecvb_sub_ip, self.ecva_sub_ip, self.netpk1)
        self.send_verify_tga_tga_flow(self.tg_sub_interface_list,self.tgb_ses,self.ecvb_sub_ip,self.netpk1)


    def add_dnat_rules(self):
        self.step.genStep("Adding DNAT rules")
        for i in range(1,self.vrf_count+1):
            pointer = 0
            data={}
            pri=20000
            for j in range(1,self.vrf_count+1):
                if j==i:
                    pointer=pointer+2
                    continue
                else:
                    subnet = str(int(self.ecvb_sub_ip[pointer].split(".")[-1]) - 1)
                    first_oct = ".".join(self.ecvb_sub_ip[pointer].split(".")[:3])
                    subnet1 = str(int(self.ecva_sub_ip[pointer].split(".")[-1]) - 1)
                    first_oct1 = ".".join(self.ecva_sub_ip[pointer].split(".")[:3])
                    data[str(pri)]= {"match": {"acl": "", "matchstr": {"dst_ip": first_oct+"."+subnet+"/30"}},
                                      "set": {"dst_vrf": int(self.vrf_id_list["vrf"+str(j)]), "trans_dst_ip": ""}, "comment": "", "enable": True,
                                      "gms_marked": True, "misc": ""}
                    data[str(pri+300)]= {"match": {"acl": "", "matchstr": {"dst_ip": first_oct1+"."+subnet1+"/30"}},
                                      "set": {"dst_vrf": int(self.vrf_id_list["vrf"+str(j)]), "trans_dst_ip": ""}, "comment": "", "enable": True,
                                      "gms_marked": True, "misc": ""}
                    pri=pri+1
                    pointer=pointer+2
            #self.step.genInfo(data)
            postGmsRestSession(tail_url="vrf/config/maps/"+str(self.vrf_id_list["vrf"+str(i)]), post_data=data)




    def add_tg_dnat_routes(self,tg_list,ecva_sub_ip,ecvb_sub_ip):
        self.step.genStep("Adding static routes in tg for inter vrf communication")
        lst = list(zip(ecva_sub_ip,ecvb_sub_ip))
        intf = 1
        for i in tg_list:
            gw=2
            for j in range(0,len(lst),2):
                first_oct1 = ".".join(lst[j][0].split(".")[:3])
                first_oct2 = ".".join(lst[j][1].split(".")[:3])
                subnet1 = str(int(lst[j][0].split(".")[-1])- 1)
                cmd1 = "ip route add %s.%s/30 via %s dev %s" % (first_oct1, subnet1,first_oct1+"."+str(gw),"eth1."+str(intf))
                #self.step.genInfo(cmd1)
                subnet2 = str(int(lst[j][1].split(".")[-1])- 1)
                cmd2 = "ip route add %s.%s/30 via %s dev %s" % (first_oct2, subnet2,first_oct1+"."+str(gw),"eth1."+str(intf))
                #self.step.genInfo(cmd2)
                i.execute(cmd1)
                i.execute(cmd2)
                if subnet1=="252":
                    gw=2
            intf=intf+25


    def add_security_policies(self):
        # ((n*2)-1)*n number of security policies added if we have equal number of zones else n*n in case of only default zones
        self.step.genStep("Adding Security policies for inter vrf communication")
        data={}
        data["data"]={}
        data["settings"]={ "map1": { "logging": { "imp_fw_drop": "2"}}}
        data["option"]={"merge": False,"templateApply": False}
        for i in range(1,self.vrf_count+1):
            vrf_id1=str(self.vrf_id_list["vrf" + str(i)])
            zone_id1=self.vrf_zone_id[str(self.vrf_id_list["vrf"+str(i)])]
            #zone_id1 = str(self.vrf_zone_id[str(self.vrf_id_list["vrf" + str(i)])]["0"]["id"])
            for j in range(1,self.vrf_count+1):
                vrf_id2 = str(self.vrf_id_list["vrf" + str(j)])
                zone_id2 = self.vrf_zone_id[str(self.vrf_id_list["vrf" + str(j)])]
                #zone_id2 = str(self.vrf_zone_id[str(self.vrf_id_list["vrf" + str(j)])]["0"]["id"])
                #data["data"]["map1"]={zone_id1+"_"+zone_id2: {'prio': {'65535': {'comment': '', 'misc': {'logging_priority': 0, 'logging': 'disable', 'rule': 'enable'}, 'set': {'action': 'deny'}, 'gms_marked': True, 'match': {}}, '20000': {'comment': '', 'misc': {'logging_priority': 0, 'logging': 'disable', 'rule': 'enable'}, 'set': {'action': 'allow'}, 'gms_marked': True, 'match': {}}}}}
                data["data"]["map1"]=self.add_zone_zone_map(zone_id1,zone_id2)
                postGmsRestSession(tail_url="vrf/config/securityPolicies/" + vrf_id1+"_"+vrf_id2, post_data=data)

    def add_zone_zone_map(self,vrf_a_zone,vrf_b_zone):
        self.step.genStep("Adding zone to vrf mapping security policies")
        dict={}
        zone_a_id= [v['id'] for k, v in list(vrf_a_zone.items()) if "id" in v]
        zone_b_id= [v['id'] for k, v in list(vrf_b_zone.items()) if "id" in v]
        count=1
        for i in zone_a_id:
            for j in zone_b_id:
                if i==j:
                    continue
                else:
                    #self.step.genInfo("adding rule between "+str(i)+"_"+str(j)+"security policy count :"+str(count))
                    dict[str(i)+"_"+str(j)]={'prio': {'65535': {'comment': '', 'misc': {'logging_priority': 0, 'logging': 'disable', 'rule': 'enable'}, 'set': {'action': 'deny'}, 'gms_marked': True, 'match': {}}, '20000': {'comment': '', 'misc': {'logging_priority': 0, 'logging': 'disable', 'rule': 'enable'}, 'set': {'action': 'allow'}, 'gms_marked': True, 'match': {}}}}
                    count=count+1
        return dict

    def send_verify_tga_tgb_flow(self,tgs,ecva_list,ecvb_list,netpk):
        self.step.genStep("sending ping flows to verify security policy between tga to tgb side ip's")
        for i in tgs:
            pointer=0
            for j in range(self.vrf_count):
                self.send_ping_or_tcp_or_udp(dst_ip=ecvb_list[pointer], tga=i,proto="icmp")
                pointer=pointer+2
        time.sleep(5)
        count=0
        for i in tgs:
            pointer=0
            for itm,j in enumerate(range(self.vrf_count)):
                output = self.GetFlowWithVrfId1(netpk, src=ecva_list[count], dst=ecvb_list[pointer],protocol="icmp")
                match_acl = [x for x in [x for x in output if "General" in x][0]["General"]["Segments"] if "Source Segment" in x]
                #self.step.genInfo("Actual:"+match_acl[0]["Source Segment"]+" Expected:"+"vrf" + str(count+1))
                assert_true("vrf" + str(count+1) in match_acl[0]["Source Segment"])
                match_acl = [x for x in [x for x in output if "General" in x][0]["General"]["Segments"] if "Dest Segment" in x]
                #self.step.genInfo("Actual:" + match_acl[0]["Dest Segment"] + " Expected:" + "vrf" + str(itm+1))
                assert_true("vrf" + str(itm+1) in match_acl[0]["Dest Segment"])
                pointer = pointer + 2
            count=count+25

    def send_verify_tga_tga_flow(self,tgs_int,tgs_ses,ecva_list,netpk):
        self.step.genStep("sending ping flows to verify security policy between tga to tga side ip's")
        ip=[]
        for i in range(0,len(ecva_list),2):
            ip.append(ecva_list[i])
        #self.step.genInfo(ip)
        if self.vrf_count >= 26:
            pointer = 25
            for count,i in enumerate(tgs_int):
                for j in range(self.vrf_count):
                    if j+1 not in (int(x.split(".")[-1]) for x in i) :
                        self.send_ping_or_tcp_or_udp(dst_ip=ip[pointer], tga=tgs_ses[count+1],proto="icmp")
                        #logger.info(i[0]+":"+ip[pointer])
                        pointer=pointer+1
                        if pointer > 126:
                            pointer = 0
                    else:
                        continue
        else:
            pass
            #self.step.genInfo("vrf count less than 25 so no ping between tga to tga")


        if self.vrf_count >= 26:
            pointer = 25
            for count,i in enumerate(tgs_int):
                for j in range(self.vrf_count):
                    if j+1 not in (int(x.split(".")[-1]) for x in i) :
                        #self.send_ping_or_tcp_or_udp(dst_ip=ip[pointer], tga=tgs[count+1],proto="icmp")
                        #logger.info(i[0]+":"+ip[pointer])
                        output = self.GetFlowWithVrfId1(netpk, src=ip[int(i[0].split(".")[-1])-1], dst=ip[pointer],protocol="icmp", uptime="anytime")
                        match_acl = [x for x in [x for x in output if "General" in x][0]["General"]["Segments"] if "Source Segment" in x]
                        #self.step.genInfo("Actual:" + match_acl[0]["Source Segment"] + " Expected:" + "vrf" + str(i[0].split(".")[-1]))
                        assert_true("vrf" + str(i[0].split(".")[-1]) in match_acl[0]["Source Segment"])
                        match_acl = [x for x in [x for x in output if "General" in x][0]["General"]["Segments"] if "Dest Segment" in x]
                        #self.step.genInfo("Actual:" + match_acl[0]["Dest Segment"] + " Expected:" + "vrf" + str(pointer+1))
                        assert_true("vrf" + str(pointer+1) in match_acl[0]["Dest Segment"])
                        pointer=pointer+1
                        if pointer > 126:
                            pointer = 0
                    else:
                        continue
        else:
            pass
            #self.step.genInfo("vrf count less than 25 so no ping between tga to tga")

