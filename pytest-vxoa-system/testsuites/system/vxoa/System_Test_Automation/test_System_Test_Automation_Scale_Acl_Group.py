import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.gmsrestsession import *
import copy


pytestmark = [
    pytest.mark.system_test_scale_automation,
    pytest.mark.test_system_automation_scale_acl_group
]
class TestSystemTestAutomationScaleAclGroup(SystemVxoaSystemTestAutomationTemp,TestCase):
    """
    VXOA-61598: GMS-19691 Testcase to configure 500 address groups and service groups and verify tcp and udp traffic
    """
    def init(self):
        self.address_group_len = 500
        self.service_group_len = 500
        self.tcp_src_port_start = 5001
        self.tcp_dst_port_start = 6001
        self.udp_src_port_start = 2001
        self.udp_dst_port_start = 3001
        self.vlans = 63
        self.vrf_count = 75

    def test_systest_scale_acl_group(self):
        self.configureBulkAddressGroup(total=self.address_group_len)
        self.configureBulkServiceGroup([self.tcp_src_port_start, self.tcp_dst_port_start,
                                        self.udp_src_port_start, self.udp_dst_port_start])
        self.sub_interfces = [["lan0." + str(x) for x in range(1, 26)], ["lan1." + str(x) for x in range(1, 26)],
                              ["lan2." + str(x) for x in range(1, 26)], ["lan3." + str(x) for x in range(1, 26)],
                              ["lan4." + str(x) for x in range(1, 26)]]

        #self.step.genInfo("Test case to verify adding and deletion of 500 ACL entries(5 acl's * 100) with vrf segments !")
        self.appliance_acl=["ACL"+str(x) for x in range(7)]

        #self.step.genInfo("Configure routes in TGA")
        self.config_intra_tg_routes(self.tg_sub_interface_list,self.ecva_sub_ip,self.ecvb_sub_ip,self.tga_ses)
        #self.step.genInfo("Configure routes in TGB")
        self.config_intra_tg_routes(self.tg_sub_interface_list, self.ecvb_sub_ip,self.ecva_sub_ip, self.tgb_ses)

        #self.step.genInfo("Configure deployment page of ecva with vlan interface and vrf's")
        self.config_sp_subint(self.ec_sub_interface_list,self.ecva_sub_ip, self.sp1)
        #self.step.genInfo("Configure deployment page of ecvb with vlan interface and vrf's")
        self.config_sp_subint(self.ec_sub_interface_list,self.ecvb_sub_ip,self.sp2)

        self.vrf_id_list = self.get_all_segment_id()

        #self.step.genInfo("Configure ACL entries in ecva")
        self.config_acl_group(self.sps[0], self.vlans)
        #self.step.genInfo("Configure ACL entries in ecvb")
        self.config_acl_group(self.sps[1], self.vlans)

        for cnt,bio in enumerate(self.overlays):
            self.createBIO_vrf_scale(name=bio,acl_type=self.appliance_acl[cnt])
        time.sleep(30)
        self.gmsrest.addApplyOverlays()
        time.sleep(90)

        self.step.genInfo("send ping,tcp and udp traffic and verify flows")
        #self.send_traffic_verify_acl(mvlan=self.vlans)
        self.send_traffic_verify_acl(mvlan=20)

    def config_acl_group(self, sp, max_vlan=75):
        #self.step.genInfo("configuring acl entries with tcp_client port start range:"+str(src_tcp)+"tcp_server start range:"+str(dst_tcp))
        #self.step.genInfo("configuring acl entries with udp_client port start range:" + str(src_udp) + "udp_server start range:" + str(dst_udp))
        data = {"data": {}, "options": {"merge": False, "delDependent": True}}
        vlan = 1
        itr = 1
        src_add_grp_iter = 1
        dst_add_grp_iter = 251
        src_srv_grp_tcp_iter = 1
        dst_srv_grp_tcp_iter = 126
        src_srv_grp_udp_iter = 251
        dst_srv_grp_udp_iter = 376
        pointer=0
        prio=110
        for count1, i in enumerate(self.sub_interfces):
            data["data"][self.appliance_acl[count1]] = {"entry": {}}
            for count2, itm in enumerate(i):
                if vlan <= max_vlan and vlan<=self.vrf_count*3:
                    data["data"][self.appliance_acl[count1]]["entry"][str(prio)] = {"comment": "", "gms_marked": False,
                        "permit": True,
                        "src_addrgrp_groups": "AG"+str(src_add_grp_iter),
                        "dst_addrgrp_groups": "AG"+str(dst_add_grp_iter),
                        "src_srvcgrp_groups": "SG"+str(src_srv_grp_tcp_iter),
                        "dst_srvcgrp_groups": "SG"+str(dst_srv_grp_tcp_iter),
                        "protocol": "tcp", "vlan": itm[:5]+str(itr)}
                    data["data"][self.appliance_acl[count1]]["entry"][str(prio+1)] = {"comment": "",
                        "gms_marked": False, "permit": True,
                        "src_addrgrp_groups": "AG" + str(src_add_grp_iter),
                        "dst_addrgrp_groups": "AG" + str(dst_add_grp_iter),
                        "src_srvcgrp_groups": "SG" + str(src_srv_grp_tcp_iter+1),
                        "dst_srvcgrp_groups": "SG" + str(dst_srv_grp_tcp_iter+1),
                        "protocol": "tcp", "vlan": itm[:5]+str(itr)}
                    data["data"][self.appliance_acl[count1]]["entry"][str(prio+2)] = {"comment": "",
                        "gms_marked": False, "permit": True,
                        "src_addrgrp_groups": "AG" + str(src_add_grp_iter),
                        "dst_addrgrp_groups": "AG" + str(dst_add_grp_iter),
                        "src_srvcgrp_groups": "SG" + str(src_srv_grp_udp_iter),
                        "dst_srvcgrp_groups": "SG" + str(dst_srv_grp_udp_iter),
                        "protocol": "udp","vlan": itm[:5]+str(itr)}
                    data["data"][self.appliance_acl[count1]]["entry"][str(prio+3)] = {"comment": "",
                        "gms_marked": False, "permit": True,
                        "src_addrgrp_groups": "AG" + str(src_add_grp_iter),
                        "dst_addrgrp_groups": "AG" + str(dst_add_grp_iter),
                        "src_srvcgrp_groups": "SG" + str(src_srv_grp_udp_iter + 1),
                        "dst_srvcgrp_groups": "SG" + str(dst_srv_grp_udp_iter + 1),
                        "protocol": "udp","vlan": itm[:5]+str(itr)}

                    vlan = vlan + 1
                    pointer = pointer + 4
                    src_add_grp_iter += 4
                    dst_add_grp_iter += 4
                    src_srv_grp_tcp_iter += 2
                    dst_srv_grp_tcp_iter += 2
                    src_srv_grp_udp_iter += 2
                    dst_srv_grp_udp_iter += 2
                    prio=prio+4
                    itr=itr+1
                else:
                    continue
        self.step.genInfo(data)
        appliancePostBySp(tail_url="acls", data=data, sp=sp)

    def send_traffic_verify_acl(self, mvlan):
        src_udp = self.udp_src_port_start
        dst_udp = self.udp_dst_port_start
        src_tcp = self.tcp_src_port_start
        dst_tcp = self.tcp_dst_port_start
        vlan = 1
        pointer = 0
        prio = 110
        ag_pointer = 1
        sg_pointer = 1
        for count1, i in enumerate(self.sub_interfces):
            for count2, itm in enumerate(i):
                if vlan < mvlan: #vlan<=self.vrf_count:
                    #self.step.genInfo("Sending tcp,udp and ping traffic from tga to tgb")
                    self.step.genInfo("{} Start {} interface traffic from {}:{} to {}:{} ".format(
                        count2, itm, self.ecva_sub_ip[pointer], str(src_tcp), self.ecvb_sub_ip[pointer], str(dst_tcp)))
                    self.send_ping_or_tcp_or_udp(src_ip=self.ecva_sub_ip[pointer], dst_ip=self.ecvb_sub_ip[pointer],
                                                 tga=self.tga_ses[count1], tgb=self.tgb_ses[count1], proto="tcp", dst_port=str(dst_tcp),
                                                 src_port=str(src_tcp))
                    self.send_ping_or_tcp_or_udp(src_ip=self.ecva_sub_ip[pointer], dst_ip=self.ecvb_sub_ip[pointer],
                                                 tga=self.tga_ses[count1], tgb=self.tgb_ses[count1], proto="udp", dst_port=str(dst_udp),
                                                 src_port=str(src_udp))
                    self.send_ping_or_tcp_or_udp(src_ip=self.ecva_sub_ip[pointer], dst_ip=self.ecvb_sub_ip[pointer],
                                                 tga=self.tga_ses[count1], tgb=self.tgb_ses[count1], proto="tcp",
                                                 dst_port=str(dst_tcp+1),
                                                 src_port=str(src_tcp+1))
                    self.send_ping_or_tcp_or_udp(src_ip=self.ecva_sub_ip[pointer], dst_ip=self.ecvb_sub_ip[pointer],
                                                 tga=self.tga_ses[count1], tgb=self.tgb_ses[count1], proto="udp",
                                                 dst_port=str(dst_udp+1),
                                                 src_port=str(src_udp+1))
                    time.sleep(20)
                    self.step.genInfo("1. TCP flow verification")
                    out=self.GetFlowWithVrfId1(self.nepks[0], src=self.ecva_sub_ip[pointer], dst=self.ecvb_sub_ip[pointer], protocol="tcp",port1=str(src_tcp),port2=str(dst_tcp))
                    match_acl = [x for x in [x for x in out if "General" in x][0]["General"]["Route"] if "Priority in Map (ACL)" in x]
                    assert_true(str(prio) in match_acl[0]["Priority in Map (ACL)"])
                    match_src_add_grp = [x for x in [x for x in out if "AVC/DNS" in x][0]["AVC/DNS"]["ACL Groups"] if "Src Address Group" in x]
                    assert_true("ag"+str(ag_pointer) in match_src_add_grp[0]["Src Address Group"])
                    match_dst_add_grp = [x for x in [x for x in out if "AVC/DNS" in x][0]["AVC/DNS"]["ACL Groups"] if "Dst Address Group" in x]
                    assert_true("ag" + str(ag_pointer + 250) in match_dst_add_grp[0]["Dst Address Group"])
                    match_src_srv_grp = [x for x in [x for x in out if "AVC/DNS" in x][0]["AVC/DNS"]["ACL Groups"] if "Src Service Group" in x]
                    assert_true("sg" + str(sg_pointer) in match_src_srv_grp[0]["Src Service Group"])
                    match_dst_srv_grp = [x for x in [x for x in out if "AVC/DNS" in x][0]["AVC/DNS"]["ACL Groups"] if "Dst Service Group" in x]
                    assert_true("sg" + str(sg_pointer + 125) in match_dst_srv_grp[0]["Dst Service Group"])
                    self.step.genInfo("1. TCP flow verification done")

                    self.step.genInfo("2. TCP flow verification")
                    out = self.GetFlowWithVrfId1(self.nepks[0], src=self.ecva_sub_ip[pointer], dst=self.ecvb_sub_ip[pointer], protocol="tcp", port1=str(src_tcp+1), port2=str(dst_tcp+1))
                    match_acl = [x for x in [x for x in out if "General" in x][0]["General"]["Route"] if "Priority in Map (ACL)" in x]
                    assert_true(str(prio+1) in match_acl[0]["Priority in Map (ACL)"])
                    match_src_add_grp = [x for x in [x for x in out if "AVC/DNS" in x][0]["AVC/DNS"]["ACL Groups"] if "Src Address Group" in x]
                    assert_true("ag" + str(ag_pointer + 1) in match_src_add_grp[0]["Src Address Group"])
                    match_dst_add_grp = [x for x in [x for x in out if "AVC/DNS" in x][0]["AVC/DNS"]["ACL Groups"] if "Dst Address Group" in x]
                    assert_true("ag" + str(ag_pointer + 251) in match_dst_add_grp[0]["Dst Address Group"])
                    match_src_srv_grp = [x for x in [x for x in out if "AVC/DNS" in x][0]["AVC/DNS"]["ACL Groups"] if "Src Service Group" in x]
                    assert_true("sg" + str(sg_pointer + 1) in match_src_srv_grp[0]["Src Service Group"])
                    match_dst_srv_grp = [x for x in [x for x in out if "AVC/DNS" in x][0]["AVC/DNS"]["ACL Groups"] if "Dst Service Group" in x]
                    assert_true("sg" + str(sg_pointer + 126) in match_dst_srv_grp[0]["Dst Service Group"])
                    self.step.genInfo("2. TCP flow verification done")

                    self.step.genInfo("1. UDP flow verification")
                    out=self.GetFlowWithVrfId1(self.nepks[0], src=self.ecva_sub_ip[pointer], dst=self.ecvb_sub_ip[pointer], protocol="udp",port1=str(src_udp),port2=str(dst_udp))
                    match_acl = [x for x in [x for x in out if "General" in x][0]["General"]["Route"] if "Priority in Map (ACL)" in x]
                    assert_true(str(prio+2) in match_acl[0]["Priority in Map (ACL)"])
                    match_src_add_grp = [x for x in [x for x in out if "AVC/DNS" in x][0]["AVC/DNS"]["ACL Groups"] if "Src Address Group" in x]
                    assert_true("ag" + str(ag_pointer + 2) in match_src_add_grp[0]["Src Address Group"])
                    match_dst_add_grp = [x for x in [x for x in out if "AVC/DNS" in x][0]["AVC/DNS"]["ACL Groups"] if "Dst Address Group" in x]
                    assert_true("ag" + str(ag_pointer + 252) in match_dst_add_grp[0]["Dst Address Group"])
                    match_src_srv_grp = [x for x in [x for x in out if "AVC/DNS" in x][0]["AVC/DNS"]["ACL Groups"] if "Src Service Group" in x]
                    assert_true("sg" + str(sg_pointer + 250) in match_src_srv_grp[0]["Src Service Group"])
                    match_dst_srv_grp = [x for x in [x for x in out if "AVC/DNS" in x][0]["AVC/DNS"]["ACL Groups"] if "Dst Service Group" in x]
                    assert_true("sg" + str(sg_pointer + 375) in match_dst_srv_grp[0]["Dst Service Group"])
                    self.step.genInfo("1. UDP flow verification done")

                    self.step.genInfo("2. UDP flow verification")
                    out=self.GetFlowWithVrfId1(self.nepks[0], src=self.ecva_sub_ip[pointer], dst=self.ecvb_sub_ip[pointer], protocol="udp",port1=str(src_udp+1),port2=str(dst_udp+1))
                    match_acl = [x for x in [x for x in out if "General" in x][0]["General"]["Route"] if "Priority in Map (ACL)" in x]
                    assert_true(str(prio+3) in match_acl[0]["Priority in Map (ACL)"])
                    match_src_add_grp = [x for x in [x for x in out if "AVC/DNS" in x][0]["AVC/DNS"]["ACL Groups"] if "Src Address Group" in x]
                    assert_true("ag" + str(ag_pointer + 3) in match_src_add_grp[0]["Src Address Group"])
                    match_dst_add_grp = [x for x in [x for x in out if "AVC/DNS" in x][0]["AVC/DNS"]["ACL Groups"] if "Dst Address Group" in x]
                    assert_true("ag" + str(ag_pointer + 253) in match_dst_add_grp[0]["Dst Address Group"])
                    match_src_srv_grp = [x for x in [x for x in out if "AVC/DNS" in x][0]["AVC/DNS"]["ACL Groups"] if "Src Service Group" in x]
                    assert_true("sg" + str(sg_pointer + 251) in match_src_srv_grp[0]["Src Service Group"])
                    match_dst_srv_grp = [x for x in [x for x in out if "AVC/DNS" in x][0]["AVC/DNS"]["ACL Groups"] if "Dst Service Group" in x]
                    assert_true("sg" + str(sg_pointer + 376) in match_dst_srv_grp[0]["Dst Service Group"])
                    self.step.genInfo("2. UDP flow verification done")

                    vlan = vlan + 1
                    pointer = pointer + 2
                    src_udp=src_udp+2
                    src_tcp=src_tcp+2
                    dst_tcp=dst_tcp+2
                    dst_udp=dst_udp+2
                    ag_pointer = ag_pointer + 4
                    sg_pointer = sg_pointer + 2
                    prio = prio + 4

                else:
                    continue

    def addAclPolicy(self, sp, acl_name=None, priority=None, data=None):
        self.step.genInfo("Add acl policy")
        nepk_id = self.getNepkId(sp)
        acl_policies = self.getAclPolicy(sp)
        rule = {}
        for key, val in list(data.items()):
            rule[key] = val
        rule['comment'] = "Added by ACL group automation"
        rule['permit'] = True
        new_entry = {
                acl_name: {
                    "entry": {
                        priority: rule
                    }
                }
            }
        data1 = {}
        data1["options"] = {"merge": False, "delDependent": True}
        if not acl_policies:
            data1["data"] = new_entry
        else:
            acl_policies.update(new_entry)
            data1["data"] = acl_policies
        resp = postGmsRestSession(GmsRestURL.GMS_ACL_POST % nepk_id, data1)
        time.sleep(10)
        return resp

    def config_sp_subint(self, sub_interfces, ecv_sub_ip, sp):
        self.step.genStep("Configuring Vlan interfaces in EC deployment page")
        self.output = applianceGetBySp(RestURL.DEPLOYMENT,sp)
        pointer = 1
        vlan = 1
        for j in sub_interfces:
            for rtr,i in enumerate(self.output["modeIfs"]):
                    for count,itm in enumerate(range(len(j))):
                        if vlan <= self.vrf_count and j[0][:4] == i['ifName']:
                            new={'comment': '', 'harden': 0, 'zone': 0, 'maxBW': {}, 'wanNexthop': '0.0.0.0', 'ip': ecv_sub_ip[pointer], 'mask': 30, 'lanSide': True, 'wanSide': False, 'vrf': 0, 'behindNAT': 'none', 'dhcp': False,'label': '','vlan':vlan}
                            self.output["modeIfs"][rtr]["applianceIPs"].append(new)
                            vlan = vlan + 1
                            pointer = pointer + 2
                        else:
                            continue
        self.step.genInfo(self.output)
        appliancePostBySp(RestURL.DEPLOYMENT, self.output,sp)
        self.output1 = applianceGetBySp(RestURL.DEPLOYMENT,sp)
        #self.step.genInfo("data after deployment page update")
        #self.step.genInfo(self.output1)

    def after(self):
        self.step.genStep("Deleting Address group and Service group one by one")
        for i in range(self.address_group_len):
            self.deleteAddressGroup(name="AG"+str(i+1))
            self.deleteServiceGroup(name="SG"+str(i+1))
        self.deleteAddressGroup(name="AG501")
        self.deleteAddressGroup(name="AG502")


