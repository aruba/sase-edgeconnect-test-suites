from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
from api.common.vrcli import *

import re

class esw5_shaping_per_interface_temp(SystemVxoaVRFTemp,FlowsHelpers):
    """
        This is a template for Enforce Inbound passthrough shaper per interface

        author: Vasundhra Gupta
        """

    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.step.genStep("Started Initial setup")
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.sps = ApMgmGlobals.getallAppliance()
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.appliances=self.drive_data["appliances"]
        self.tg_ip = self.drive_data["tg_ip"]
        self.wanem_src_ip = self.drive_data["wanem_src_ip"]
        self.tg_names = self.drive_data['tg_names']
        self.tcp_ports = self.drive_data['tcp_port']
        self.wanem_name = self.drive_data['wanem_name']
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']

        self.traffic_src1 = self.drive_data['traffic_src'][0]
        self.traffic_dst1 = self.drive_data['traffic_dst'][0]
        self.gmsrest = GmsRest()
        self.tgs_name = [self.traffic_src1, self.traffic_dst1]
        if self.tgs_name: self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        self.wanems = unittest_globals.UnitTestGlobals.getTestbed().WEs()
        ssh_private_key = None
        self.wanem_session = session.Wan_Emulator(self.wanems[0], ssh_private_key=ssh_private_key)
        self.tga_session = self.tgs[0]['tgsess']
        self.tgb_session = self.tgs[1]['tgsess']
        self.output_file_name_PT = 'out.txt'
        self.output_file_name_SDWAN = 'out1.txt'
        self.deviation = 0.1
        self.deviation_SDWAN = 0.4
        self.test_appliance = self.sps[1]
        self.peer_appliance = self.sps[0]

        self.interface = 'wan0'
        self.traffic_src_PT = self.wanem_name[0]
        self.traffic_src_SDWAN = self.tg_names[0]
        self.traffic_dst = self.tg_names[1]
        self.traffic_src_type_PT = 'wanem'
        self.traffic_src_type_SDWAN = 'tg'
        self.traffic_dst_type = 'tg'
        self.src_ip_PT = self.wanem_src_ip[0]
        self.src_ip_SDWAN = self.tg_ip[0]
        self.dst_ip = self.tg_ip[1]

        #self.init()
        # Testcase specific init will override this
        self.step.genInfo("Completed Initial setup")

    def configure_system_license(self, sps, lic_name):
        sp_session = ApplianceSession(sps)
        cmd_list = ['conf t',
                    'internal set modify - /cn/tunneld/portal/config/registration/license/%s/enable value bool true'
                    % (lic_name), 'exit']
        list(map(lambda x: sp_session.execute(x), cmd_list))

    def configure_max_system_bw(self, sps, interface_type, direction, bw):
        sp_session = ApplianceSession(sps)
        # cmd_list =['conf t',"system bandwidth max %s" % (bw)]
        cmd_list = ['conf t', "shaper %s %s max-bandwidth %s" % (direction, interface_type, bw), 'exit']
        list(map(lambda x: sp_session.execute(x), cmd_list))

    def enableDisableInboundshaping(self, sps, interface_type, action):
        sp_session = ApplianceSession(sps)
        cmd_list = ['configure terminal', 'shaper inbound %s %s' % interface_type, action, 'exit']
        list(map(lambda x: sp_session.execute(x), cmd_list))

    def configure_max_interface_bw(self, sps, interface, bw):
        sp_session = ApplianceSession(sps)
        cmd_list = ['conf t', 'interface %s inbound-max-bw %s' % (interface, bw), 'exit']
        list(map(lambda x: sp_session.execute(x), cmd_list))

    def verifyFlowsBw(self, src_sess, exp_bw,output_file_name,deviation,inbound_shaping='enable'):
        self.step.genStep('Verify shaped bandwidths are correct.')
        iperf_client_output = src_sess.execute('cat {}'.format(output_file_name))
        lines = iperf_client_output.split("\n")
        for line in lines:
            match_obj = re.match(".*\s+(\S+)\s+\wbits/sec.*", line)
            # if match_obj != None:
            #     break
        act_bw = match_obj.group(1)
        self.step.genInfo('Bw - act Mbps: %s, exp Mbps: %s, deviation: %s.' % (act_bw, exp_bw,deviation))

        if inbound_shaping == 'disable':
            assert_false(abs(float(exp_bw) - float(act_bw)) <= float(exp_bw) * deviation,
                        "Actual Bandwidth is within Expected range")
        else:
            assert_true(abs(float(exp_bw) - float(act_bw)) <= float(exp_bw) * deviation,
                    "Actual Bandwidth is higher than deviation allowed")

        self.step.genInfo("Inbound Shaping: %s" % inbound_shaping)
        self.step.genInfo("Actual Bandwidth is as Expected")

    def update_deployment_bw_lic(self,sp=None,interface=None,int_in_bw={},int_out_bw={},sys_in_bw={},sys_out_bw={},
                                 ec_license='mini',inbound_shaping='enable'):
        self.step = StepGenerator(self.__class__.__doc__)
        self.step.genStep("Updating Deployment profile for %s" % str(sp['name']))

        sp_nepk = self.getApplianceID(sp['name'])
        sp_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % str(sp_nepk))

        index = 0
        for intf in sp_deployment['modeIfs']:
            if sp_deployment['modeIfs'][index]['ifName'] == interface:
                interface_index = index
            index = index+1

        if int_in_bw != {}:
            sp_deployment['modeIfs'][interface_index]['applianceIPs'][0]['maxBW']['inbound'] = int_in_bw
        if int_out_bw != {}:
            sp_deployment['modeIfs'][interface_index]['applianceIPs'][0]['maxBW']['outbound'] = int_out_bw
        if ec_license == "mini":
            lic_data = {"ecMini": True, "ecPlus": False, "ecBoost": False, "ecBoostBW": 0, "ecTier": "","ecTierBW": 0}
        elif ec_license == 'base':
            lic_data = {"ecMini": False, "ecPlus": False, "ecBoost": False, "ecBoostBW": 0, "ecTier": "", "ecTierBW": 0}
        elif ec_license == 'baseplus':
            lic_data = {"ecMini": False, "ecPlus": True, "ecBoost": False, "ecBoostBW": 0, "ecTier": "", "ecTierBW": 0}
        elif ec_license == '100 Mbps':
            lic_data = {"ecMini": False, "ecPlus": False, "ecBoost": False, "ecBoostBW": 0, "ecTier":ec_license,
                        "ecTierBW": 100000}
        elif ec_license == '500 Mbps':
            lic_data = {"ecMini": False, "ecPlus": False, "ecBoost": False, "ecBoostBW": 0, "ecTier":ec_license,
                        "ecTierBW": 500000}
        elif ec_license == 'Unlimited':
            lic_data = {"ecMini": False, "ecPlus": False, "ecBoost": False, "ecBoostBW": 0, "ecTier":ec_license,
                        "ecTierBW": 1000000000}

        sp_deployment['sysConfig']['license'] = lic_data

        if sys_in_bw != {}:
            sp_deployment['sysConfig']['maxInBW'] = sys_in_bw
        if sys_out_bw != {}:
            sp_deployment['sysConfig']['maxBW'] = sys_out_bw

        if inbound_shaping == 'enable':
            sp_deployment['sysConfig']['maxInBWEnabled'] = True
        else :
            sp_deployment['sysConfig']['maxInBWEnabled'] = False

        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % str(sp_nepk), sp_deployment)

    def VerifyInboundShapingPassthroughTunnel(self,sp,exp_bw,loop=5,deviation=0.1,inbound_shaping='enable'):
        sp_nepk = self.getApplianceID(sp['name'])
        total_PT_bw = 0
        for i in range(loop):
            data = {"type": "interface", "name": self.interface, "filter": "3"}
            RT_stats = postGmsRestSession(GmsRestURL.GMS_REALTIMESTATS % sp_nepk, data)
            self.step.genInfo("PT BW : %s" % RT_stats)
            PT_bw = RT_stats['RX_BYTES'][0][1]
            PT_bw = (int(PT_bw) * 8 /1024) /1000
            self.step.genInfo("PT BW : %s" % PT_bw)
            total_PT_bw = total_PT_bw + PT_bw

        avg_PT_bw = total_PT_bw/loop
        self.step.genInfo("AVG PT BW : %s %s" % (avg_PT_bw,exp_bw))

        if inbound_shaping == 'enable':
            assert_true(abs(float(exp_bw) - float(avg_PT_bw)) <= float(exp_bw) * deviation,
                    "Actual Bandwidth is higher than deviation allowed")
        else :
            assert_false(abs(float(exp_bw) - float(avg_PT_bw)) <= float(exp_bw) * deviation,
                         "Actual Bandwidth is within Expected range")

        self.step.genInfo("Actual Bandwidth : %s Expected Bandwidth : %s" % (avg_PT_bw, exp_bw))
        self.step.genStep("Bandwidth is within the expected Range")

    def VerifyInboundShapingSDWANTunnel(self,sp,exp_bw,tunnel_name,loop=5,deviation=0.4,inbound_shaping='enable'):
        sp_nepk = self.getApplianceID(sp['name'])
        total_ST_bw = 0
        for i in range(loop):
            data = {"type": "tunnel", "name": tunnel_name, "filter": "3"}
            RT_stats = postGmsRestSession(GmsRestURL.GMS_REALTIMESTATS % sp_nepk, data)
            self.step.genInfo("RT Stats : %s" % RT_stats)
            ST_bw = RT_stats['WTX_BYTES'][0][1]
            ST_bw = (int(ST_bw) * 8 / 1024) / 1000
            self.step.genInfo("ST BW : %s" % ST_bw)
            total_ST_bw = total_ST_bw + ST_bw

        avg_ST_bw = total_ST_bw / loop
        self.step.genInfo("AVG ST BW : %s %s" % (avg_ST_bw, exp_bw))
        self.step.genInfo("Inbound Shaping: %s" % inbound_shaping)
        if inbound_shaping == 'enable':
            assert_true(abs(float(exp_bw) - float(avg_ST_bw)) <= float(exp_bw) * deviation,
                    "Actual Bandwidth is higher than deviation allowed")
        else :
            assert_false(abs(float(exp_bw) - float(avg_ST_bw)) <= float(exp_bw) * deviation,
                         "Actual Bandwidth is within Expected range")

        self.step.genInfo("Actual Bandwidth : %s Expected Bandwidth : %s" % (avg_ST_bw, exp_bw))
        self.step.genStep("Bandwidth is within the expected Range")

    def getBondedTunnelName(self, spsession):

        ret = spsession.execute("show tunnel summary")
        name = re.findall("(bondedTunnel_\d+)",ret)[0]
        self.step.genInfo("Bonded Tunnel Name is %s" % name)
        return name

    def VerifyShowShaperInboundMaxRate(self,sp_session,exp_bw):
        key = False
        for i in range(0, 5):
            show_op = sp_session.execute('show shaper configured')
            lines = show_op.split("\n")
            max_rates = []
            for line in lines:
                match_obj = re.match(".*Max Rate\(cfg\/dyn\) : (\d+).*",line)
                if match_obj == None:
                    continue
                Max_rate = match_obj.group(1)
                max_rates.append(Max_rate)
            self.step.genInfo("Max rates : %s " % max_rates)
            Inbound_Max_rate = max_rates[1]
            if (int(Inbound_Max_rate)/1000 == exp_bw):
                key = True
                self.step.genInfo("Show Shaper Inbound Max Rate is as Expected")
                break
            else:
                self.step.genInfo("Show Shaper Inbound Max Rate not as Expected")
                self.step.genInfo("Sleeping for 20 Sec...")
                time.sleep(20)
        if key is True:
            self.step.genInfo("Show Shaper Inbound Max rate is as Expected")
        else:
            assert_true(key is True,"Show Shaper Inbound Max Rate not as Expected")

    def SystemVxoaShapingLimits(self):
        self.update_deployment_bw_lic(sp=self.test_appliance,interface=self.interface,int_in_bw=self.interface_in_bw,
                                      sys_in_bw=self.system_in_bw,ec_license=self.license_name,
                                      inbound_shaping=self.inbound_shaping)
        time.sleep(80)

        if self.inbound_shaping == 'enable':
            self.VerifyShowShaperInboundMaxRate(self.spsessions[1],self.exp_bw)

        self.step.genStep("######################## PASSTHROUGH TUNNEL BANDWIDTH VERIFICATION ########################")

        self.step.genStep("######################## IPERF VERIFICATION -PT ###################")

        self.tga_session.execute("pkill iperf")
        self.tgb_session.execute("pkill iperf")
        self.wanem_session.execute("pkill iperf")


        self.sendallTraffic(src=self.traffic_src_PT, dst=self.traffic_dst, ping=False, tcp_ports=["1000"], udp_ports=[],
                            src_type=self.traffic_src_type_PT, dst_type=self.traffic_dst_type, wanem_ip=self.src_ip_PT,
                            dst_ip=self.dst_ip, tcp_traffic_duration=2, output_file_name=self.output_file_name_PT,
                            save_output='yes')

        self.step.genStep(
            "Verify if Passthrough Tunnel traffic is shaped/not shaped as expected . Inbound Shaping : %s" % (
                self.inbound_shaping))
        self.verifyFlowsBw(self.wanem_session, self.exp_bw, self.output_file_name_PT,
                           inbound_shaping=self.inbound_shaping,deviation=self.deviation)
        self.abortTraffic()

        self.step.genStep("######################### REAL TIME STATS VERIFICATION - PT ###################")

        self.sendallTraffic(src=self.traffic_src_PT,dst=self.traffic_dst,ping=False,tcp_ports=[], udp_ports=['1000'],
                            src_type=self.traffic_src_type_PT, dst_type=self.traffic_dst_type, wanem_ip=self.src_ip_PT,
                            dst_ip=self.dst_ip,udp_traffic_duration=100,output_file_name=self.output_file_name_PT,
                            bandwidth='1000000M')

        self.VerifyInboundShapingPassthroughTunnel(sp=self.sps[1],exp_bw=self.exp_bw,inbound_shaping=self.inbound_shaping)

        self.abortTraffic()

        time.sleep(20)

        self.step.genStep("######################## SDWAN TUNNEL VERIFICATION ########################")

        self.step.genStep("######################### IPERF VERIFICATION - SDWAN ###################")

        self.sendallTraffic(src=self.traffic_src_SDWAN, dst=self.traffic_dst, ping=False, tcp_ports=['1000'],
                            udp_ports=[],src_type=self.traffic_src_type_SDWAN, dst_type=self.traffic_dst_type,
                            src_ip=self.src_ip_SDWAN,dst_ip=self.dst_ip, tcp_traffic_duration=4,
                            output_file_name=self.output_file_name_SDWAN,save_output='yes')

        self.step.genStep(
            "Verify if SDWAN Tunnel traffic is shaped/not shaped as expected . Inbound Shaping : %s" % (
                self.inbound_shaping))
        self.verifyFlowsBw(self.tga_session, self.exp_bw, self.output_file_name_SDWAN,
                           inbound_shaping=self.inbound_shaping, deviation=self.deviation_SDWAN)
        self.abortTraffic()


        self.step.genStep("######################### REAL TIME STATS VERIFICATION - SDWAN ###################")

        self.sendallTraffic(src=self.traffic_src_SDWAN, dst=self.traffic_dst, ping=False, tcp_ports=[],
                            udp_ports=['1000'],src_type=self.traffic_src_type_SDWAN, dst_type=self.traffic_dst_type,
                            src_ip=self.src_ip_SDWAN,dst_ip=self.dst_ip, udp_traffic_duration=1000,
                            output_file_name=self.output_file_name_SDWAN,bandwidth='1000000M')

        tunnel_name = self.getBondedTunnelName(self.spsessions[0])

        self.VerifyInboundShapingSDWANTunnel(sp=self.sps[0], exp_bw=self.exp_bw,tunnel_name=tunnel_name,inbound_shaping=self.inbound_shaping)
        self.abortTraffic()

    def tearDown(self):
        pass
        self.tga_session.execute("pkill iperf")
        self.tgb_session.execute("pkill iperf")
        self.wanem_session.execute("pkill iperf")
        self.spsessions[0].close()



