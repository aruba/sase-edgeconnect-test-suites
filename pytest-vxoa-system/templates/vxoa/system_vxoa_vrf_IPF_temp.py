from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
import re

class SystemVrfIPF(SystemVxoaVRFTemp, FlowsHelpers):
    """
    This is a VRF template for vrf inbound port forwarding testcases

    author: srath
    """
    def init(self):
        pass

    def setUp(self):
        self.vrf_init()
        self.sps = ApMgmGlobals.getallAppliance()
        self.sp1 = self.sps[0]
        self.sp2 = self.sps[2]
        self.traffic_src1 = self.drive_data['traffic_src'][0]
        self.traffic_dst1 = self.drive_data['traffic_dst'][0]
        self.traffic_dst2 = self.drive_data['traffic_dst'][1]
        self.flow_src_ip1 = self.drive_data['flow_src_ip'][0]
        self.flow_src_ip2 = self.drive_data['flow_src_ip'][1]
        self.flow_dst_ip1 = self.drive_data['flow_dst_ip'][0]
        self.flow_dst_ip2 = self.drive_data['flow_dst_ip'][1]
        self.dnat_dest_ip1 = self.drive_data["dnat_dest_ip"][0]
        self.dnat_dest_ip2 = self.drive_data["dnat_dest_ip"][1]
        self.apply_vrf_interfaces = self.drive_data["apply_vrf_interface"]
        self.HA_appliances = self.drive_data['HA_appliances']
        self.tgs_name=[self.traffic_dst1]
        if self.tgs_name: self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        self.all_src_sess = []
        self.all_dst_sess = []
        self.dst_sess1 = self.tgs[0]['tgsess']
        self.all_dst_sess.append(self.dst_sess1)
        self.dst_ip1 = self.tgs[0]['datapath_ip']
        self.ipf_src = self.drive_data['ipf_src']
        self.ipf_dst = self.drive_data['ipf_dst']
        self.ipf_target_ip = self.drive_data["ipf_target_ip"][0]
        self.ipf_port = self.drive_data['ipf_port']
        self.ipf_int = self.drive_data['ipf_int']
        self.ipf_protocol = self.drive_data['ipf_protocol']
        self.init()  # Testcase specific init will override this
        self.step.genInfo("Completed Initial setup")

    def add_ipf_rule(self, sp=None, ipf_data=None, src_subnet="0.0.0.0/0", dst_subnet="0.0.0.0/0", dst_port="", protocol="", target_ip="", target_port="", src_int="", vrf="Default"):
        self.step.genStep("Adding new IPF rules to the appliance for destination vrf %s" % vrf)
        if sp is None:
            sp = self.sps[0]
        if ipf_data is None:
            seg_id = self.get_segment_id(segment=vrf)
            ipf_data = [
                                    {
                                        "srcSubnet": src_subnet,
                                        "destSubnet": dst_subnet,
                                        "destPort": dst_port,
                                        "protocol": protocol,
                                        "targetIp": target_ip,
                                        "targetPort": target_port,
                                        "comment": "Automation IPF",
                                        "srcIf": src_int,
                                        "vrf_id": seg_id
                                    }
                        ]
        appliancePostBySp(RestURL.VRF_INBOUND_PORT_FORWARDING, ipf_data, sp)
        self.step.genInfo("New IPF rules added to the appliance")

    def del_ipf_rule(self, sp=None):
        self.step.genStep("Delete IPF rules from the appliance")
        if sp is None:
            sp = self.sps[0]
        ipf_data = []
        appliancePostBySp(RestURL.VRF_INBOUND_PORT_FORWARDING, ipf_data, sp)
        self.step.genInfo("IPF rules deleted from the appliance")

    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.abortTraffic(only_source=True)
            self.resetFlows()
            self.del_ipf_rule()
            for src_sess in self.all_src_sess:
                src_sess.close()
            for dst_sess in self.all_dst_sess:
                dst_sess.close()
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)