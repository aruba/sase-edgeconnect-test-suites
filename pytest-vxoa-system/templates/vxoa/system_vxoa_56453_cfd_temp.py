from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
from api.common.generatetraffic import createSpecificTgInfos
from api.common.vrcli import *

class SystemVxoa56453CFDTemp(SystemVxoaVRFTemp, FlowsHelpers):
    """
    This is a VRF template for CFD: VXOA-56453
    author: Anil Rao
    """

    def init(self):
        pass

    def setUp(self):
        self.vrf_init()
        self.sps = ApMgmGlobals.getallAppliance()
        self.sp1 = self.sps[0]
        self.sp2 = self.sps[1]
        self.spsessions = [ApplianceSession(x) for x in self.sps]

        self.traffic_src = self.drive_data['traffic_src'][0]
        self.traffic_dst = self.drive_data['traffic_dst'][0]
        self.flow_dst_ip = self.drive_data['flow_dst_ip'][0]
        self.flow_dst_ip1 = self.drive_data['flow_dst_ip1'][0]
        self.loopback_int = self.drive_data["loopbacks"][0]
        self.loopback_ip_mask = self.drive_data["loopbacks"][1]
        self.appliances = self.drive_data["appliances"]
        self.blue_segment = self.drive_data['all_segments'][0]
        self.red_segment = self.drive_data['all_segments'][1]
        self.blue_zone = self.drive_data['user_zones'][0]
        self.red_zone = self.drive_data['user_zones'][1]
        self.ecva_mgmt_ip = self.drive_data["ecva_mgmt_ip"][0]
        self.Catchall = self.drive_data["BIO"][0]
        self.ecva_lan0 = self.tb_params["ecva-lan0"]
        self.ecvb_lan0 = self.tb_params["ecvb-lan0"]

        self.tgs_name=[self.traffic_src, self.traffic_dst]
        if self.tgs_name: self.tgs = createSpecificTgInfos(self.tgs_name, 'full', ssh_private_key=None)
        self.all_src_sess = []
        self.all_dst_sess = []
        self.src_sess1 = self.tgs[0]['tgsess']
        self.all_src_sess.append(self.src_sess1)
        self.src_ip1 = self.tgs[0]['datapath_ip']
        self.dst_sess1 = self.tgs[1]['tgsess']
        self.all_dst_sess.append(self.dst_sess1)
        self.dst_ip1 = self.tgs[1]['datapath_ip']

        self.init()  # Testcase specific init will override this
        self.step.genInfo("Completed Initial setup")

    def set_label(self, data=None):
        '''
        This method is used to post interface labels data to Orchestrator
        :param data: Interface labels data
        :return: None
        '''
        if data == None:
            data={"wan":{"1":{"name":"MPLS1","active":'true',"topology":0}, "2":{"name":"INET1","active":'true',"topology":0},
                         "3":{"name":"LTE","active":'true',"topology":0}, "6":{"name":"MPLS2","active":'true',"topology":0},
                         "7":{"name":"INET2","active":'true',"topology":0}},
                  "lan":{"4":{"name":"Voice","active":'true',"topology":0}, "5":{"name":"Data","active":'true',"topology":0}}}
        postGmsRestSession(GmsRestURL.GMS_INTERFACELABELS, data)
        self.step.genInfo("Waiting for interface labels to get applied to appliances")
        time.sleep(60)
        self.step.genStep("Interface labels applied successfully to Appliances")

    def get_label_ids(self, labels=None):
        '''
        This method is used to get the label ids for label names
        :param labels: list of label names
        :return: list of label ids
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

    def traceroute_status(self, session, flow_dst_ip, ip_to_be_verified=None):
        '''
        This method verifies if specified IP (flow_dst_ip) is listed in traceroute output
        :param session: appliance/tg session
        :param flow_dst_ip: destination/flow IP to be verified in traceroute output
        :return:
        '''
        if ip_to_be_verified is None:
            ip_to_be_verified = flow_dst_ip
        traceroute_output = session.execute("traceroute {}".format(flow_dst_ip))
        self.step.genInfo("traceroute_output: \n {}".format(traceroute_output))
        output = traceroute_output.split("\n")
        j = 1
        for eachline in output:
            if eachline.strip(" ").startswith(str(j)):
                j = j + 1
                if ip_to_be_verified in eachline:
                    self.traceroute_flag = 1
                    break
        return self.traceroute_flag

    def ping_status(self, session, flow_dst_ip):
        '''
        This method verifies if specified IP (flow_dst_ip) is reachable via ping
        :param session: appliance/tg session
        :param flow_dst_ip: destination/flow IP to be verified in ping output
        :return:
        '''
        ping_output = session.execute("ping {} -c 5".format(flow_dst_ip))
        self.step.genInfo("ping_output: \n {}".format(ping_output))
        if '64 bytes from {}'.format(flow_dst_ip) in ping_output:
            self.ping_flag = 1
        return self.ping_flag
