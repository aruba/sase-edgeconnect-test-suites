import lab_credentials
import time

from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp

class SystemVxoaCodeCoverageTemp(SystemVxoaVRFTemp, FlowsHelpers):
    """
    This is a VRF template for code coverage testcases

    author: mchavda
    """
    def init(self):
        pass

    def setUp(self):
        self.vrf_init()
        self.sps = ApMgmGlobals.getallAppliance()
        self.sp1 = self.sps[0]
        self.sp2 = self.sps[1]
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
        self.apply_vrf_interface1 = self.drive_data["apply_vrf_interface"][0]
        self.apply_vrf_interface2 = self.drive_data["apply_vrf_interface"][1]
        self.tgs_name=[self.traffic_src1, self.traffic_src2, self.traffic_dst1, self.traffic_dst2]
        if self.tgs_name: self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        self.all_src_sess = []
        self.all_dst_sess = []
        self.src_sess1 = self.tgs[0]['tgsess']
        self.all_src_sess.append(self.src_sess1)
        self.src_sess2 = self.tgs[1]['tgsess']
        self.all_src_sess.append(self.src_sess2)
        self.dst_sess1 = self.tgs[2]['tgsess']
        self.all_dst_sess.append(self.dst_sess1)
        self.dst_sess2 = self.tgs[3]['tgsess']
        self.all_dst_sess.append(self.dst_sess2)
        #self.nepks = [self.getApplianceID(self.sp1['name']), self.getApplianceID(self.sp2['name'])]

        self.beyond9000 = compareApplianceVersion(self.allspsessions[1], (lab_credentials.get('ip_0386')))
        etx = '\x03'  # <Ctrl+C>

        self.init()  # Testcase specific init will override this
        self.step.genInfo("Completed Initial setup")

    def after(self):
        pass
        # res = tgsession.execute(etx, timeout=10)  # <Ctrl+C> to make sure quit password prompt

    def tearDown(self):
        try:
            self.step.genStep("Restore settings as part of Tear down process.")
            self.after()
            #self.abortTraffic()
            #self.resetFlows()
            for src_sess in self.all_src_sess:
                src_sess.close()
            for dst_sess in self.all_dst_sess:
                dst_sess.close()
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
