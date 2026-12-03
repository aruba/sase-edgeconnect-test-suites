from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
import re

class SystemVrfSanityUsecasesTemp(SystemVxoaVRFTemp, FlowsHelpers):
    """
    This is a VRF template for sanity use cases testcases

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
        self.traffic_src2 = self.drive_data['traffic_src'][1]
        self.traffic_dst1 = self.drive_data['traffic_dst'][0]
        self.traffic_dst2 = self.drive_data['traffic_dst'][1]
        self.flow_src_ip1 = self.drive_data['flow_src_ip'][0]
        self.flow_src_ip2 = self.drive_data['flow_src_ip'][1]
        self.flow_dst_ip1 = self.drive_data['flow_dst_ip'][0]
        self.flow_dst_ip2 = self.drive_data['flow_dst_ip'][1]
        self.dnat_dest_ip1 = self.drive_data["dnat_dest_ip"][0]
        self.dnat_dest_ip2 = self.drive_data["dnat_dest_ip"][1]
        self.BIO1 = self.drive_data["BIO"][0]
        self.ports = self.drive_data['ports']
        self.dnat_rule_id = self.drive_data['dnat_rule_id']
        self.snat_ip = self.drive_data['snat_ip']
        self.route = self.drive_data["route"]
        self.route_prefix = self.route[0]
        self.route_nexthop = self.route[1]
        self.route_interface = self.route[2]
        self.apply_vrf_interface1 = self.drive_data["apply_vrf_interface"][0]
        self.apply_vrf_interface2 = self.drive_data["apply_vrf_interface"][1]
        self.tgs_name=[self.traffic_src1, self.traffic_src2, self.traffic_dst1, self.traffic_dst2]
        if self.tgs_name: self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        self.all_src_sess = []
        self.all_dst_sess = []
        self.src_sess1 = self.tgs[0]['tgsess']
        self.all_src_sess.append(self.src_sess1)
        self.src_ip1 = self.tgs[0]['datapath_ip']
        self.src_sess2 = self.tgs[1]['tgsess']
        self.all_src_sess.append(self.src_sess2)
        self.src_ip2 = self.tgs[1]['datapath_ip']
        self.dst_sess1 = self.tgs[2]['tgsess']
        self.all_dst_sess.append(self.dst_sess1)
        self.dst_ip1 = self.tgs[2]['datapath_ip']
        self.dst_sess2 = self.tgs[3]['tgsess']
        self.all_dst_sess.append(self.dst_sess2)
        self.dst_ip2 = self.tgs[3]['datapath_ip']
        self.init()  # Testcase specific init will override this
        self.step.genInfo("Completed Initial setup")

    def add_route_vrf(self, sps=None, prefix="0.0.0.0/0", nexthop="0.0.0.0", interface="default", metric=50, dir="ANY", vrf="Default", zone=None):
        self.step.genStep("Adding route for vrf %s" % vrf)
        if sps is None:
            sps = self.sps
        vrf_id = self.get_segment_id(segment=vrf)
        route_data = {
                      "prefix": {
                        prefix: {
                          "nhop": {
                            nexthop: {
                              "interface": {
                                interface: {
                                  "comment": "Automation",
                                  "metric": metric,
                                  "dir": dir,
                                  "gms_marked": False
                                }
                              }
                            }
                          }
                        }
                      }
                    }
        if zone:
            zone_id = self.get_zone_id_vrf(vrf, zone)
            route_data['prefix'][prefix]['nhop'][nexthop]["interface"][interface]['zone_id'] = zone_id
        else:
            #for zone as None zone_id is 65534 (65535 reserved for Default seg Unknown zone -Observed from restAPI results)
            route_data['prefix'][prefix]['nhop'][nexthop]["interface"][interface]['zone_id'] = 65534
        tail_url = RestURL.VRF_SUBNETS3_CONFIGURED % str(vrf_id)
        list(map(lambda x: appliancePostBySp(tail_url, route_data, x), sps))
        self.step.genInfo("route added for vrf %s" % vrf)

    def clear_script(self):
        """
        Test case specific teardown can be override
        :return:
        """
        pass
    def tearDown(self):
        try:
            self.clear_script()  # testcase specific teardown
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.abortTraffic()
            self.resetFlows()
            for src_sess in self.all_src_sess:
                src_sess.close()
            for dst_sess in self.all_dst_sess:
                dst_sess.close()
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

