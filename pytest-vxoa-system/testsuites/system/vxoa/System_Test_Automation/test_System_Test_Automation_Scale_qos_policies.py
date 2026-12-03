import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.gmsrestsession import *

pytestmark = [
    pytest.mark.system_test_scale_automation,
    pytest.mark.test_system_automation_scale_qos_policies,
    pytest.mark.skip()
]
class TestSystemTestAutomationScaleQosPolicies(SystemVxoaSystemTestAutomationTemp,TestCase):
    """
    VXOA-61441:
    Initial TB state.

    Test case to scale max qos policy rules per appliance
    """

    def test_systest_scale_qos_policies(self):
        # self.tg_sub_interface_list=[["eth1." + str(x) for x in range(1, 26)], ["eth1." + str(x) for x in range(26, 51)],
        #                     ["eth1." + str(x) for x in range(51, 76)]]
        # self.ec_sub_interface_list = [["lan0." + str(x) for x in range(1, 26)], ["lan1." + str(x) for x in range(1, 26)],
        #                       ["lan2." + str(x) for x in range(1, 26)]]
        # self.step.genInfo("Configure routes in TGA")
        # self.config_intra_tg_routes(self.tg_sub_interface_list,self.ecva_sub_ip,self.ecvb_sub_ip,self.tga_ses)
        # self.step.genInfo("Configure routes in TGB")
        # self.config_intra_tg_routes(self.tg_sub_interface_list, self.ecvb_sub_ip,self.ecva_sub_ip, self.tgb_ses)
        # self.step.genInfo("Configure deployment page of ecva with vlan interface and vrf's")
        # self.config_sp_subint(self.ec_sub_interface_list,self.ecva_sub_ip, self.sp1)
        # self.step.genInfo("Configure deployment page of ecvb with vlan interface and vrf's")
        # self.config_sp_subint(self.ec_sub_interface_list,self.ecvb_sub_ip,self.sp2)
        qos=["trust-lan","be","af11","af12","af13","af21","af22","af23","af31","af32","af33","af41","af42","af43","cs1","cs2","cs3","cs4","cs5","cs6","cs7","ef"]
        perm=[]
        for i in range(len(qos)):
            for j in range(1,len(qos)):
                perm.append((qos[i],qos[j]))

        self.overlays=["overlay1"]
        # for cnt,bio in enumerate(self.overlays):
        #     self.createBIO_vrf_scale(name=bio)
        # time.sleep(30)
        # self.gmsrest.addApplyOverlays()
        overlay_id=self.get_overlay_id(self.overlays[0])
        src_udp=2000
        dst_udp=3000
        src_tcp=5000
        dst_tcp=6000
        prio=11
        pointer=0
        data={
          "options": {
            "activeMap": "map1"
          },
          "data": {"map1": {"self": "map1","prio": { }}}}
        data=applianceGetBySp(RestURL.QOS_MAPS, self.sp1)
        for i in range(1,63):    #add 197 entries + default 3 = total 200 entries per qos map. 66*3 entries=198
            if i>=62:
                data["data"]["map1"]["prio"][str(prio)] = {"self": str(prio), "comment": "", "gms_marked": False,"match": {"0": {"self": 0, "acl": "","src_ip": self.ecva_sub_ip[pointer] + "/30","dst_ip": self.ecvb_sub_ip[pointer] + "/30","overlay": str(overlay_id),
                             "protocol": "icmp"}}, "set": {"0": {"self": 0, "lan_qos": perm[pointer][0], "traffic_class": 1, "wan_qos": perm[pointer][1]}}}
                data["data"]["map1"]["prio"][str(prio+1)]= {"self": str(prio+1),"comment": "","gms_marked": False,"match": {"0": {"self": 0,"acl": "","src_ip":self.ecva_sub_ip[pointer]+"/30","dst_ip": self.ecvb_sub_ip[pointer]+"/30","overlay": str(overlay_id),"src_port":str(src_tcp),"dst_port":str(dst_tcp),
                              "protocol": "tcp"}},"set": {"0": {"self": 0,"lan_qos":perm[pointer+1][0],"traffic_class": 1,"wan_qos": perm[pointer+1][1]}}}
            elif i<62:
                data["data"]["map1"]["prio"][str(prio)]= {"self": str(prio),"comment": "","gms_marked": False,"match": {"0": {"self": 0,"acl": "","src_ip": self.ecva_sub_ip[pointer]+"/30","dst_ip": self.ecvb_sub_ip[pointer]+"/30","overlay": str(overlay_id),
                              "protocol": "icmp"}},"set": {"0": {"self": 0,"lan_qos":perm[pointer][0],"traffic_class": 1,"wan_qos": perm[pointer][1]}}}
                data["data"]["map1"]["prio"][str(prio+1)]= {"self": str(prio+1),"comment": "","gms_marked": False,"match": {"0": {"self": 0,"acl": "","src_ip":self.ecva_sub_ip[pointer]+"/30","dst_ip": self.ecvb_sub_ip[pointer]+"/30","overlay": str(overlay_id),"src_port":str(src_tcp),"dst_port":str(dst_tcp),
                              "protocol": "tcp"}},"set": {"0": {"self": 0,"lan_qos": perm[pointer+1][0],"traffic_class": 1,"wan_qos": perm[pointer+1][1]}}}
                data["data"]["map1"]["prio"][str(prio+2)]= {"self": str(prio+2),"comment": "","gms_marked": False,"match": {"0": {"self": 0,"acl": "","src_ip": self.ecva_sub_ip[pointer]+"/30","dst_ip": self.ecvb_sub_ip[pointer]+"/30","overlay": str(overlay_id),"src_port": str(src_udp),"dst_port": str(dst_udp),
                              "protocol": "udp"}},"set": {"0": {"self": 0,"lan_qos": perm[pointer+2][0],"traffic_class": 1,"wan_qos": perm[pointer+2][1]}}}
            else:
                continue

            prio=prio+3
            pointer=pointer+3
            src_udp = src_udp + 1
            src_tcp = src_tcp + 1
            dst_tcp = dst_tcp + 1
            dst_udp = dst_udp + 1

        logger.info(data)
        appliancePostBySp(RestURL.QOS_MAPS, data, self.sp1)


    def tearDown(self):
        time.sleep(20)
        del_qos={"map1":{}}
        for i in range(1,200):
            del_qos["map1"][str(i)]=""
        appliancePostBySp(RestURL.QOS_MAPS_DELETE_RULES, del_qos, self.sp1)
        pass