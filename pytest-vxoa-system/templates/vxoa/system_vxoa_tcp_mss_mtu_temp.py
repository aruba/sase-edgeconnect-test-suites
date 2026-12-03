import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
from api.common.vrcli import *
#from templates.vxoa.system_vxoa_shaping_limits_temp import *
#from templates.vxoa.system_vxoa_shaping_limits_temp import SystemVxoaShapingLimitsTemp
import re

class SystemVxoaTcpMssMtuTemp(SystemVxoaVRFTemp):
    """
        This is a template for TCP MSS MTU Feature Gap automation

        author: Pavan
        """

    def init(self):
        pass

    def setUp(self):
        self.vrf_init()
        self.spsessions = self.allspsessions
        # self.spsessions = [self.spsessions[0],self.spsessions[2]]

        # self.appliances=self.drive_data["appliances"]
        # self.HA_apps=self.drive_data["HA_appliances"]
        self.tga_client_src_ip = self.tb_params['TGA-ETH1']
        self.tgb_server_dst_ip = self.tb_params['TGB-ETH1']

        self.tga_client_src_ip_v6 = self.tb_params['TGA-ETH1-V6']
        self.tgb_server_dst_ip_v6 = self.tb_params['TGB-ETH1-V6']

        # self.port = self.drive_data['tcp_port']
        # #self.tg_ip = self.drive_data["tg_ip"]
        #
        # self.tg_names = self.drive_data['tg_names']
        self.wanem_name = self.tb_params['PORTAL_ACCOUNT']+'-wanem'
        self.wanem_interfaces = self.drive_data['wanem_interfaces']

        self.traffic_src1 = self.tb_params['PORTAL_ACCOUNT']+'-TGA'
        self.traffic_dst1 = self.tb_params['PORTAL_ACCOUNT']+'-TGB'

        self.tgs_name = [self.traffic_src1, self.traffic_dst1]
        if self.tgs_name: self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        
        self.tga_client = self.tgs[0]
        self.tgb_server = self.tgs[1]

        self.tg_srv_mtu = 9000
        self.tg_cli_mtu = 9000

        self.mtu_lan0_tg_wanem_eth1 = 9000
        self.mtu_lan0_tg_wanem_eth2 = 9000


        self.ol_tunnel_name = self.drive_data['overlay_tunnel_name']
        self.ul_tunnel_name = self.drive_data['underlay_tunnel_name']
        self.ha_tunnel_name_ecva = self.drive_data['ha_tunnel_name_ecva']
        self.ha_tunnel_name_ecvb = self.drive_data['ha_tunnel_name_ecvb']
        self.ha_tunnel_name_ecvb = self.drive_data['ha_tunnel_name_ecvb']

        
        self.wanems = unittest_globals.UnitTestGlobals.getTestbed().WEs()
        ssh_private_key = None
        self.wanem_session = session.Wan_Emulator(self.wanems[0], ssh_private_key=ssh_private_key)

        self.total_seconds = 180
        self.interval = 10

        self.init()
        # Testcase specific init will override this
        self.step.genInfo("Completed Initial setup")



    def modifyWanemMtu(self, wanem, mtu_list=[1500,1500],flap=True,interface_list=['eth1', 'eth2']):
        try:
            delay = 60
            index = 0
            # fixme may want to search for tunnel down to reduce delay

            for interface in interface_list:
                self.step.genInfo("Set ifconfig %s mtu %s" % (interface, mtu_list[index]))
                wanem.execute("ifconfig {0} mtu {1}".format(interface, mtu_list[index]))
                index = index+1
            if flap == True:
                for interface in interface_list:
                    wanem.execute("ifconfig {0} down".format(interface))
                self.step.genInfo('Network down, wait {0} seconds and bring up'.format(delay))
                time.sleep(delay)
                for interface in interface_list:
                    wanem.execute("ifconfig {0} up".format(interface))

            self.step.genInfo('Wait {0} seconds up'.format(60))
            time.sleep(60)
        finally:
            self.step.genInfo('MTU change to {0} in interfaces {1} done'.format(mtu_list,interface_list))

    def configureWanemV6route(self,wanem):
        self.step.genInfo("Configure IPv6 routes for wanem to reach TGA and TGB via eth1  and eth2 respoectively")
        self.step.genInfo(
            ("Run  ip route add " + lab_credentials.get('ip6_0884') + "/64 via {} dev eth1").format(self.tb_params['ECVA-WAN0-V6']))
        wanem.execute(
            ("ip route add " + lab_credentials.get('ip6_0884') + "/64 via {} dev eth1").format(self.tb_params['ECVA-WAN0-V6']))

        self.step.genInfo(
            ("Run  ip route add " + lab_credentials.get('ip6_0892') + "/64 via {} dev eth2").format(self.tb_params['ECVB-WAN0-V6']))
        wanem.execute(
            ("ip route add " + lab_credentials.get('ip6_0892') + "/64 via {} dev eth2").format(self.tb_params['ECVB-WAN0-V6']))

        self.step.genInfo("sysctl -w net.ipv6.conf.all.forwarding=1")
        wanem.execute("sysctl -w net.ipv6.conf.all.forwarding=1")

        self.step.genInfo("sysctl -w net.ipv6.conf.default.forwarding=1")
        wanem.execute("sysctl -w net.ipv6.conf.default.forwarding=1")

        self.step.genInfo("ifdown eth1")
        wanem.execute("ifdown eth1")

        self.step.genInfo("ifdown eth2")
        wanem.execute("ifdown eth2")

        time.sleep(10)

        self.step.genInfo("ifup eth1")
        wanem.execute("ifup eth1")

        self.step.genInfo("ifup eth2")
        wanem.execute("ifup eth2")


    def restoreConfigureWanemV6route(self,wanem):
        self.step.genInfo("Remove IPv6 routes for wanem to reach TGA and TGB via eth1  and eth2 respoectively ")

        self.step.genInfo(
            ("Run  ip route del " + lab_credentials.get('ip6_0884') + "/64 via {} dev eth1").format(self.tb_params['ECVA-WAN0-V6']))
        wanem.execute(("ip route del " + lab_credentials.get('ip6_0884') + "/64 via {} dev eth1").format(self.tb_params['ECVA-WAN0-V6']))

        self.step.genInfo(
            ("Run  ip route del " + lab_credentials.get('ip6_0892') + "/64 via {} dev eth2").format(self.tb_params['ECVB-WAN0-V6']))
        wanem.execute(("ip route del " + lab_credentials.get('ip6_0892') + "/64 via {} dev eth2").format(self.tb_params['ECVB-WAN0-V6']))

    def verifyTunnelMTU(self,sp_session,tunnel_name,exp_mtu):
        for i in range(1,26):
            self.step.genInfo("check tunnel mtu Iteration : %s Time Elapsed : %s secs" % (i , i*5))
            self.step.genInfo("Tunnel name : %s and Expected MTU : %s" % (tunnel_name,exp_mtu))
            show_op = sp_session.execute("show tunnel %s" % tunnel_name)
            self.step.genInfo("show tunnel output : %s" % show_op)
            act_mtu=re.findall(r" MTU:\s+(\S+)",show_op)[0]
            self.step.genInfo("Actual MTU: %s ,Expected MTU : %s" % (int(act_mtu),exp_mtu))
            if int(act_mtu) in  exp_mtu:
                break
            else:
                self.step.genInfo("In def:verifyTunnelMTU,  Sleeping for 5 Sec")
                time.sleep(5)

        assert_true(int(act_mtu) in  exp_mtu, "Actual MTU %s != %s Expected MTU" %(act_mtu, exp_mtu))

    def verifyTunnelMTUAssymetric(self,sp_session,tunnel_name,exp_mtu):
        for i in range(0,25):
            self.step.genInfo("check tunnel mtu Iteration : %s Time Elapsed : %s secs" % (i , i*5))
            self.step.genInfo("Tunnel name : %s and Expected MTU : %s" % (tunnel_name,exp_mtu))
            show_op = sp_session.execute("show tunnel %s" % tunnel_name)
            self.step.genInfo("show tunnel output : %s" % show_op)
            act_mtu=re.findall(r" MTU:\s+(\S+)",show_op)[0]
            self.step.genInfo("Actual MTU: %s ,Expected MTU : %s" % (int(act_mtu),exp_mtu))
            if int(act_mtu) in exp_mtu:
                break
            else:
                self.step.genInfo("In def:verifyTunnelMTUAssymetric Sleeping for 5 Sec")
                time.sleep(5)

        assert_true(int(act_mtu) in exp_mtu , "Actual MTU %s != %s Expected MTU" %(act_mtu, exp_mtu))



    def EnableDisableAutoMTUD(self, label, action, mtu=1500):
        cur_cfg = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        label_id = self.get_label_ids(labels=[label])[0]
        if action == 'enable':
            self.step.genStep("Enabling Auto MTU for Label %s" % label)
            cur_cfg['settings'][str(label_id)]['autoMtu'] = True
        else:
            self.step.genStep("Disabling Auto MTU for Label %s and setting MTU as %s" % (label,mtu))
            cur_cfg['settings'][str(label_id)]['autoMtu'] = False
            cur_cfg['settings'][str(label_id)]['mtu'] = mtu

        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, cur_cfg)


    def configIpHeaderstate(self, spsession,state='false'):
        '''
        internal set modify - /cn/tunneld/system/config/iph_compression value bool false  >> to disable IPH
        internal set modify - /cn/tunneld/system/config/iph_compression value bool true  >> to enable IPH
        '''

        self.step.genStep("With below command setting IP header compression to %s on %s | True -IPH enabled, False - IPH disabled" % (state , spsession.session['name']))
        self.step.genStep("internal set modify - /cn/tunneld/system/config/iph_compression value bool %s" % state)
        spsession.execute("internal set modify - /cn/tunneld/system/config/iph_compression value bool %s" % state)
        time.sleep(10)

    def configBoostTcpAcceleration(self, spsession, state='enable'):
        '''
         config terminal
         system eclicense boost bandwidth 4000
         system eclicense boost enable
        '''

        self.step.genStep("system eclicense boost bandwidth 4000")
        self.step.genStep("system eclicense boost  %s" % state)

        spsession.execute("system eclicense boost bandwidth 4000")
        spsession.execute("system eclicense boost  %s" % state)
        time.sleep(10)

    def flap_sp_interface(self, spsession, interface):

        self.step.genStep("Flapping SP Interface %s" % interface)
        spsession.execute("interface %s shutdown" % interface)
        time.sleep(20)
        spsession.execute("no interface %s shutdown" % interface)
        time.sleep(20)

    def setTunnelTypeforLables(self,labels_list,tunnel_type):
        self.step.genInfo("Setting labels %s to tunnel type %s" % (labels_list,tunnel_type))
        label_ids = self.get_label_ids(labels_list)
        cur_cfg = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        self.step.genInfo(cur_cfg)
        for label_id in label_ids:
            cur_cfg['settings'][label_id]['mode'] = tunnel_type

        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, cur_cfg)

    def tearDown(self):
        self.step.genInfo(" In temp tear down")
        # self.removeBIO()

    def interfaceConfig(self, sp, interface, mtu_val = 1500,intf_bounce=False):
        self.step.genStep("\n\nChanging following  values -->  interface: {1} mtu: {0} appliance: {2} \n\n".format(mtu_val, interface, sp['name']))
        old_interface_data = applianceGetBySp(RestURL.NETWORK_INTERFACES, sp)
        int_data = copy.deepcopy(old_interface_data)
        for index, info in enumerate(int_data['ifInfo']):
            if info['ifname'] == interface:
                #int_data['admin'] = state
                int_data['ifInfo'][index]['mtu'] = mtu_val
                appliancePostBySp(RestURL.NETWORK_INTERFACES, int_data, sp)
                time.sleep(10)
                if intf_bounce:
                    int_data['ifInfo'][index]['admin'] = False
                    appliancePostBySp(RestURL.NETWORK_INTERFACES, int_data, sp)
                    time.sleep(60)
                    int_data['ifInfo'][index]['admin'] = True
                    appliancePostBySp(RestURL.NETWORK_INTERFACES, int_data, sp)
                    time.sleep(60)
                    break
                # appliancePostBySp(RestURL.NETWORK_INTERFACES, int_data, sp)
                # time.sleep(60)
                break

    def sendIperfTrafficAndCaptureTCPDUMP(self,mss_size="8800",ping_len="8952",ipv6=False):
        self.result = ""
        self.tgs_all = [self.tga_client, self.tgb_server]

        cmd_list1 = ['killall iperf3', 'killall tcpdump', 'killall ping', 'killall ping6', 'rm -rf /tmp/tcpdumpTemp_TE1234*', 'rm -rf /tmp/pingdump_TE1234*']

        cmd_list2 = ['nohup tcpdump -i eth1 -s 0 -vvv -c 250 > %s &' , 'nohup  tcpdump -ni eth1 -s 0 -c 200 -vvvv > %s &']
        cmd_list3 = ['nohup  iperf3 -s -p 10124 > %s &', 'nohup iperf3 -c '+self.tgb_server_dst_ip+' -p 10124 -V -t 10 -b 10M -M '+mss_size+' > %s &'] #-M 8800  -t 10 seconds

        cmd_list4 = 'cat /tmp/tcpdumpTemp_TE1234_%s.log'
        cmd_list5 = 'cat /tmp/Iperf_TE1234_%s.log'

        cmd_list6 = 'nohup ping '+self.tgb_server_dst_ip+' -M do -s '+ping_len+' -c 10 > %s &'

        #ipv6
        cmd_list7 = ['nohup  iperf3 -6 -s -p 10124 > %s &', 'nohup iperf3 -6 -c '+self.tgb_server_dst_ip_v6+' -p 10124 -V -t 10 -b 10M -M '+mss_size+' > %s &'] #-M 8800  -t 10 seconds
        cmd_list8 = 'nohup ping6 '+self.tgb_server_dst_ip_v6+' -M do -s '+ping_len+' -c 10 > %s &'

        if ipv6:
            self.step.genInfo("IPv6 is enabled and set to True ")
            self.step.genInfo("old iperf commnad : %s" % cmd_list3)
            self.step.genInfo("old ping commnad : %s" % cmd_list6)
            self.step.genInfo("new iperf commnad : %s" % cmd_list7)
            self.step.genInfo("new ping commnad : %s" % cmd_list8)

            cmd_list3 = cmd_list7
            cmd_list6 = cmd_list8


        self.step.genInfo("\n\nStop any vague tcpdump or iperf or ping processes\n\n")
        for tg in self.tgs_all:
            for cmd in cmd_list1:
                result = tg["tgsess"].execute(cmd)
                self.step.genInfo(result)
        time.sleep(2)

        self.step.genInfo("\n\nStart tcpduump on both tgs \n\n")
        for tg, cmd in zip(self.tgs_all, cmd_list2):
            hup_file = "/tmp/tcpdumpTemp_TE1234_"+tg['name']+".log"
            result = tg["tgsess"].execute(cmd % hup_file )
            self.step.genInfo(result)
        time.sleep(2)

        self.step.genInfo("\n\nStart ping traffic from tga client ---> tgb server \n\n")
        ping_hup_file = "/tmp/pingdump_TE1234_" + self.tga_client['name'] + ".log"
        self.tga_client['tgsess'].execute(cmd_list6 % ping_hup_file)

        time.sleep(10)

        self.step.genInfo("\n\nStart iperf on both tgs \n\n")
        for tg, cmd in zip(self.tgs_all[::-1], cmd_list3):
            iperf_log_file = "/tmp/Iperf_TE1234_" + tg['name'] + ".log"
            result = tg["tgsess"].execute(cmd % iperf_log_file)
            time.sleep(2)
            self.step.genInfo(result)

        time.sleep(20)

        self.step.genInfo("\n\ncapture tcplogs into file on both tgs \n\n")
        self.tcpdump_server_result = self.tgb_server['tgsess'].execute(cmd_list4 % self.tgb_server['name'])
        self.tcpdump_client_result = self.tga_client['tgsess'].execute(cmd_list4 % self.tga_client['name'])

        self.step.genInfo("\n\ncapture iperf3 into file on both tgs and print them \n\n")
        self.iperf_server_result = self.tgb_server['tgsess'].execute(cmd_list5 % self.tgb_server['name'])
        self.step.genInfo(self.iperf_server_result)
        self.iperf_client_result = self.tga_client['tgsess'].execute(cmd_list5 % self.tga_client['name'])
        self.step.genInfo(self.iperf_client_result)


        self.step.genInfo("\n\ncapture ping logs into file on both tga and print them \n\n")
        self.ping_client_result = self.tga_client['tgsess'].execute("cat %s" %ping_hup_file)
        self.step.genInfo(self.ping_client_result)

        self.step.genInfo("\n\nStop any vague tcpdump or iperf or ping processes\n\n")
        for tg in self.tgs_all:
            for cmd in cmd_list1:
                result = tg["tgsess"].execute(cmd)
                self.step.genInfo(result)
        time.sleep(2)

        return self.tcpdump_server_result, self.tcpdump_client_result, self.iperf_server_result, self.iperf_client_result, self.ping_client_result

    def analyse_logs(self, server_log, client_log, expected_mss='1328', ping_pkt_len_exp='8960', ipv6=False):
        self.step.genStep("\n <<<<<<<<<<---------->>>>>>>>>>>\n !!!!   Analysing the tarffic  !!!!\n <<<<<<<<<<---------->>>>>>>>>>>\n")

        self.step.genInfo(
            "\n\n\n\t TG client  -----------  ECVA ============ sd-wan tunnel ============ ECVB  ----------- TG server \n"
            "\t %s MTU   ------------ %s MTU        %s Auto discover MTU       %s MTU ----------- %s MTU \n"
            "\t %s pkt len ------ping                                   ----------- %s ping len expected \n"
            "\t 8800 tcp pkt len   ------------ %s MSS               TUNNEL                %s MSS ----------- %s MSS expected\n\n\n"
            % (self.tg_cli_mtu, self.client_wan0_mtu, self.expected_tunnel_mtu, self.server_wan0_mtu, self.tg_srv_mtu,
               int(self.ping_pkt_len_exp)-8, self.ping_pkt_len_exp,
               self.max_tcp_mss_configured, self.max_tcp_mss_configured, self.expected_tcp_mss))

        mss_server_side = [] #1342 for tc6 and tc7
        mss_client_side = []
        ping_server_side = []
        ping_client_side = []

        for line in server_log.splitlines():
            # if ("(correct)" and "[mss") in line:
            if ("[mss" in line) and ("incorrect" not in line):
                # self.step.genInfo(line)
                mss_server_side.append(line)
            elif "ICMP echo" in line:
                # self.step.genInfo(line)
                ping_server_side.append(line)
            elif "ICMP6, echo" in line:
                # self.step.genInfo(line)
                ping_server_side.append(line)

        self.step.genStep("\n Dumping TCP Iperf Packets on Server side \n")
        self.step.genInfo(mss_server_side)
        self.step.genStep("\n Dumping Ping Packets on Server side \n")
        self.step.genInfo(ping_server_side)

        # self.step.genStep("\n Dumping Packets on Client side \n")
        # for line in client_log.splitlines():
        #     # if ("(correct)" and "[mss") in line:
        #     if ("[mss" in line) and ("incorrect" not in line):
        #         self.step.genInfo(line)
        #         mss_client_side.append(line)
        #     elif "ICMP echo" in line:
        #         self.step.genInfo(line)
        #         ping_client_side.append(line)
        #     elif "ICMP6, echo" in line:
        #         self.step.genInfo(line)
        #         ping_client_side.append(line)

        assert_true(len(ping_server_side) > 0, ("\n Alert :: No PING packets are captured, please check traffic on either side of TGs \n"))
        assert_true(len(mss_server_side) > 0, ("\n Alert :: No TCP/iperf packets are captured, please check traffic on either side of TGs \n"))

        '''
            <redacted-ip> > <redacted-ip>: ICMP echo request, id 9, seq 1, length 8808
            <redacted-ip> > <redacted-ip>: ICMP echo reply, id 9, seq 1, length 8808
            <redacted-ip> > <redacted-ip>: ICMP echo request, id 9, seq 2, length 8808
            <redacted-ip> > <redacted-ip>: ICMP echo reply, id 9, seq 2, length 8808
            
            v6 
            
            
            PING <redacted-ip>(<redacted-ip>) 8952 data bytes
            8960 bytes from fddd:1e1a:7f98:a049::3: icmp_seq=1 ttl=62 time=2.19 ms
            8960 bytes from fddd:1e1a:7f98:a049::3: icmp_seq=2 ttl=62 time=1.61 ms
            8960 bytes from fddd:1e1a:7f98:a049::3: icmp_seq=3 ttl=62 time=1.74 ms
            8960 bytes from fddd:1e1a:7f98:a049::3: icmp_seq=4 ttl=62 time=1.66 ms
            8960 bytes from fddd:1e1a:7f98:a049::3: icmp_seq=5 ttl=62 time=1.47 ms
            8960 bytes from fddd:1e1a:7f98:a049::3: icmp_seq=6 ttl=62 time=1.52 ms
            8960 bytes from fddd:1e1a:7f98:a049::3: icmp_seq=7 ttl=62 time=1.65 ms

        '''

        for ping_pkt in ping_server_side:
            if ipv6:
                self.step.genInfo("checking for ipv6 ping packet\n #############$$$$$$ \n")

                actual_ping_pkt_len = int(
                    re.match(".*length: (\d{1,4}).*ICMP6, echo [request|reply].*", ping_pkt).group(1))
                pkt_pattern = 'length: ' + ping_pkt_len_exp
            else:
                self.step.genInfo("checking for ipv4 ping packet\n #############$$$$$$ \n")

                actual_ping_pkt_len = int(re.match(".*ICMP echo [request|reply].*length (\d{1,4})", ping_pkt).group(1))
                pkt_pattern = 'length '+ ping_pkt_len_exp

            self.step.genInfo("\n\nPing Packet being analysed on server side ===>  \n \n %s \n\n ping pkt length observed is ==> %s  "
                                % (ping_pkt, actual_ping_pkt_len))

            assert_true(pkt_pattern in ping_pkt,"Actual ping pkt length %s != %s Expected ping pkt length"
                            % (actual_ping_pkt_len, ping_pkt_len_exp))

        for tcp_pkt in mss_server_side:
            actual_mss_val = int(re.match(".*mss (\d{1,4})", tcp_pkt).group(1))

            self.step.genInfo("\n\nTCP Packet being analysed on server side ===>  \n \n %s \n\n Mss  value observed is ==> %s  "
                            % (tcp_pkt, actual_mss_val))

            assert_true('mss ' + expected_mss in tcp_pkt, "Actual TCP MSS %s != %s Expected TCP MSS"
                            % (actual_mss_val, expected_mss))


    def applianceTCPMSSConfig(self, sp, tcp_mss_val=1328):
        self.step.genStep("\n\nchanging following  values -->  Maximum TCP MSS : {0} appliance: {1}\n\n".format(tcp_mss_val, sp['name']))
        system_data = applianceGet(RestURL.SYSTEM, sp)
        system_data['max_tcp_mss'] = tcp_mss_val
        response = appliancePostBySp(RestURL.SYSTEM, system_data, sp)
        assert_equal(response,'System settings successfully applied.')


    def modifyTGsMtu(self, mtu=1500,flap=True,interface='eth1'):
        try:
            delay = 60
            self.step.genInfo("\n\nSet ifconfig %s mtu %s\n\n" % (interface, mtu))
            self.tgb_server['tgsess'].execute("ifconfig {0} mtu {1}".format(interface, mtu))
            self.tga_client['tgsess'].execute("ifconfig {0} mtu {1}".format(interface, mtu))
            if flap == True:
                self.tgb_server['tgsess'].execute("ifconfig {0} down".format(interface))
                self.tga_client['tgsess'].execute("ifconfig {0} down".format(interface))
                self.step.genInfo('Network down, wait {0} seconds and bring up'.format(delay))
                time.sleep(delay)
                self.tgb_server['tgsess'].execute("ifconfig {0} up".format(interface))
                self.tga_client['tgsess'].execute("ifconfig {0} up".format(interface))
            self.step.genInfo('Wait {0} seconds up'.format(60))
            time.sleep(delay)
        finally:
            self.step.genInfo('\n\nMTU change to {0} in interfaces {1} done\n\n'.format(interface, mtu))

    def configureTG(self):
        self.step.genInfo("Configure default gateway to  point to datapath IP on eth1 of TGA and TGB.")
        self.step.genInfo((("Run  ip route add 0.0.0.0/0 via {}")).format(self.tb_params['ECVA-LAN0']))
        self.tga_client['tgsess'].execute((("ip route add 0.0.0.0/0 via {}")).format(self.tb_params['ECVA-LAN0']))
        self.step.genInfo((("Run  ip route add 0.0.0.0/0 via {}")).format(self.tb_params['ECVB-LAN0']))
        self.tgb_server['tgsess'].execute((("ip route add 0.0.0.0/0 via {}")).format(self.tb_params['ECVB-LAN0']))

    def restoreConfigureTG(self):
        self.step.genInfo("Remove default gateway from  datapath IP on eth1 of TGA and TGB.")

        self.step.genInfo((("Run ip route del  0.0.0.0/0 via {}")).format(self.tb_params['ECVA-LAN0']))
        self.tga_client['tgsess'].execute((("ip route del  0.0.0.0/0 via {}")).format(self.tb_params['ECVA-LAN0']))

        self.step.genInfo((("Run ip route del  0.0.0.0/0 via {}")).format(self.tb_params['ECVB-LAN0']))
        self.tgb_server['tgsess'].execute((("ip route del  0.0.0.0/0 via {}")).format(self.tb_params['ECVB-LAN0']))

    def configureTGv6(self):
        self.step.genInfo("Configure default gateway to  point to datapath IP on eth1 of TGA and TGB for IPV6")

        self.step.genInfo(("Run  ip route add ::/0 via {}").format(self.tb_params['ECVA-LAN0-V6']))
        self.tga_client['tgsess'].execute(("ip route add ::/0 via {}").format(self.tb_params['ECVA-LAN0-V6']))
        self.tga_client['tgsess'].execute("sysctl -w net.ipv6.conf.all.forwarding=1")
        self.tga_client['tgsess'].execute("sysctl -w net.ipv6.conf.default.forwarding=1")

        self.step.genInfo(("Run  ip route add ::/0 via {}").format(self.tb_params['ECVB-LAN0-V6']))
        self.tgb_server['tgsess'].execute(("ip route add ::/0 via {}").format(self.tb_params['ECVB-LAN0-V6']))
        self.tgb_server['tgsess'].execute("sysctl -w net.ipv6.conf.all.forwarding=1")
        self.tgb_server['tgsess'].execute("sysctl -w net.ipv6.conf.default.forwarding=1")

    def restoreConfigureTGv6(self):
        self.step.genInfo("Remove default gateway from  datapath IP on eth1 of TGA and TGB for IPV6")

        self.step.genInfo(("Run ip route del  ::/0 via {}").format(self.tb_params['ECVA-LAN0-V6']))
        self.tga_client['tgsess'].execute(("ip route del  ::/0 via {}").format(self.tb_params['ECVA-LAN0-V6']))

        self.step.genInfo(("Run ip route del  ::/0 via {}").format(self.tb_params['ECVB-LAN0-V6']))
        self.tgb_server['tgsess'].execute(("ip route del  ::/0 via {}").format(self.tb_params['ECVB-LAN0-V6']))

    def sendTcpIperfTraffic(self, server_ip, port='10124', mss_size="8800", ipv6=False):
        self.result = ""
        self.tgs_all = [self.tga_client, self.tgb_server]
        cmd_list1 = ['killall iperf3', 'killall tcpdump',  'rm -rf /tmp/tcpdumpTemp_TE1234*', 'rm -rf /tmp/pingdump_TE1234*']

        cmd_list2 = ['nohup timeout 80 tcpdump -i eth1 -s 0 -vvv -c 250 > %s &' , 'nohup  timeout 80  tcpdump -ni eth1 -s 0 -c 200 -vvvv > %s &']
        cmd_list3 = ['nohup  iperf3 -s -p '+port+' > %s &', 'nohup iperf3 -c '+self.tgb_server_dst_ip+' -p '+port+' -V -t 60 -b 10M -M '+mss_size+' > %s &'] #-M 8800  -t 10 seconds

        cmd_list4 = 'cat /tmp/tcpdumpTemp_TE1234_%s.log'
        cmd_list5 = 'cat /tmp/Iperf_TE1234_%s.log'

        # ipv6
        cmd_list7 = ['nohup  iperf3 -6 -s -p ' + port + ' %s &',
                     'nohup iperf3 -6 -c ' + server_ip + ' -p ' + port + ' -V -t 60 -b 10M -M ' + mss_size + ' > %s &']  # -M 8800  -t 10 seconds

        if ipv6:
            self.step.genInfo("IPv6 is enabled and set to True ")
            self.step.genInfo("old iperf commnad : %s" % cmd_list3)
            self.step.genInfo("new iperf commnad : %s" % cmd_list7)
            cmd_list3 = cmd_list7

        self.step.genInfo("\n\nStop any vague tcpdump or iperf or iperf processes\n\n")
        for tg in self.tgs_all:
            for cmd in cmd_list1:
                result = tg["tgsess"].execute(cmd)
                self.step.genInfo(result)
        time.sleep(2)

        self.step.genInfo("\n\nStart tcpdump on both tgs \n\n")
        for tg, cmd in zip(self.tgs_all, cmd_list2):
            hup_file = "/tmp/tcpdumpTemp_TE1234_" + tg['name'] + ".log"
            result = tg["tgsess"].execute(cmd % hup_file)
            self.step.genInfo(result)
        time.sleep(2)

        self.step.genInfo("\n\nStart iperf on both tgs \n\n")
        for tg, cmd in zip(self.tgs_all[::-1], cmd_list3):
            iperf_log_file = "/tmp/Iperf_TE1234_" + tg['name'] + ".log"
            result = tg["tgsess"].execute(cmd % iperf_log_file)
            time.sleep(2)
            self.step.genInfo(result)

        time.sleep(100)

        self.step.genInfo("\n\ncapture tcpdumplogs into file on both tgs \n\n")
        tcpdump_server = self.tgb_server['tgsess'].execute(cmd_list4 % self.tgb_server['name'])
        tcpdump_client = self.tga_client['tgsess'].execute(cmd_list4 % self.tga_client['name'])

        self.step.genInfo("\n\ncapture iperf3 into file on both tgs and print them \n\n")
        iperf_server = self.tgb_server['tgsess'].execute(cmd_list5 % self.tgb_server['name'])
        self.step.genInfo(iperf_server)
        iperf_client = self.tga_client['tgsess'].execute(cmd_list5 % self.tga_client['name'])
        self.step.genInfo(iperf_client)

        self.step.genInfo("\n\nStop any vague tcpdump or iperf or ping processes\n\n")
        for tg in self.tgs_all:
            for cmd in cmd_list1:
                result = tg["tgsess"].execute(cmd)
                self.step.genInfo(result)
        time.sleep(2)

        return tcpdump_server, tcpdump_client, iperf_server, iperf_client

    def analyseTCPIperfLogs(self, tcpdump_srv_side, tcpdump_client_side, expected_mss='1328'):
        self.step.genStep(
            "\n <<<<<<<<<<---------->>>>>>>>>>>\n !!!!   Analysing the tarffic  !!!!\n <<<<<<<<<<---------->>>>>>>>>>>\n")

        self.step.genInfo(
            "\n\n\n\t TG client  -----------  ECVA ============ sd-wan tunnel ============ ECVB  ----------- TG server \n"
            "\t %s MTU   ------------ %s MTU        %s Auto discover MTU       %s MTU ----------- %s MTU \n"
            "\t 8800 tcp pkt len   ------------ %s MSS               TUNNEL                %s MSS ----------- %s MSS expected\n\n\n"
            % (
            self.tg_cli_mtu, self.client_wan0_mtu, self.expected_tunnel_mtu, self.server_wan0_mtu, self.tg_srv_mtu,
            self.max_tcp_mss_configured, self.max_tcp_mss_configured, self.expected_tcp_mss))

        mss_server_side = []  # 1342 for tc6 and tc7 06959586
        mss_client_side = []

        for line in tcpdump_srv_side.splitlines():
            # if ("(correct)" and "[mss") in line:
            if ("[mss" in line) and ("incorrect" not in line):
                # self.step.genInfo(line)
                mss_server_side.append(line)

        self.step.genStep("\n Dumping TCP Iperf Packets on Server side \n")
        self.step.genInfo(mss_server_side)

        # self.step.genStep("\n Dumping Packets on Client side \n")
        # for line in client_log.splitlines():
        #     # if ("(correct)" and "[mss") in line:
        #     if ("[mss" in line) and ("incorrect" not in line):
        #         self.step.genInfo(line)
        #         mss_client_side.append(line)

        assert_true(len(mss_server_side[1::]) > 0,
                    ("\n Alert :: No TCP/iperf packets are captured, please check traffic on either side of TGs \n"))

        for tcp_pkt in mss_server_side[1::]:
            actual_mss_val = int(re.match(".*mss (\d{1,4})", tcp_pkt).group(1))
            self.step.genInfo(
                "\n\nTCP Packet being analysed on server side ===>  \n \n %s \n\n Mss  value observed is ==> %s  "
                % (tcp_pkt, actual_mss_val))
            assert_true('mss ' + expected_mss in tcp_pkt, "Actual TCP MSS %s != %s Expected TCP MSS"
                        % (actual_mss_val, expected_mss))

    def sendIcmpTraffic(self, server_ip, ping_len="8952", count='20', ipv6=False):
        self.result = ""
        self.tgs_all = [self.tga_client, self.tgb_server]

        cmd_list1 = ['killall tcpdump', 'killall ping', 'killall ping6',
                     'rm -rf /tmp/tcpdumpTemp_TE1234*', 'rm -rf /tmp/pingdump_TE1234*']
        cmd_list2 = ['nohup tcpdump -i eth1 -s 0 -vvv -c 250 > %s &',
                     'nohup  tcpdump -ni eth1 -s 0 -c 200 -vvvv > %s &']

        cmd_list4 = 'cat /tmp/tcpdumpTemp_TE1234_%s.log'
        cmd_list5 = 'cat /tmp/Iperf_TE1234_%s.log'
        cmd_list6 = 'nohup ping ' + self.tgb_server_dst_ip + ' -M do -s ' + ping_len + ' -c ' + count + ' > %s &'

        # ipv6
        cmd_list8 = 'nohup ping6 ' + self.tgb_server_dst_ip_v6 + ' -M do -s ' + ping_len + ' -c ' + count + ' > %s &'

        if ipv6:
            self.step.genInfo("IPv6 is enabled and set to True ")
            self.step.genInfo("old ping commnad : %s" % cmd_list6)
            self.step.genInfo("new ping commnad : %s" % cmd_list8)
            cmd_list6 = cmd_list8

        self.step.genInfo("\n\nStop any vague tcpdump or iperf or ping processes\n\n")
        for tg in self.tgs_all:
            for cmd in cmd_list1:
                result = tg["tgsess"].execute(cmd)
                self.step.genInfo(result)
        time.sleep(2)

        self.step.genInfo("\n\nStart tcpduump on both tgs \n\n")
        for tg, cmd in zip(self.tgs_all, cmd_list2):
            hup_file = "/tmp/tcpdumpTemp_TE1234_" + tg['name'] + ".log"
            result = tg["tgsess"].execute(cmd % hup_file)
            self.step.genInfo(result)
        time.sleep(2)

        self.step.genInfo("\n\nStart ping traffic from tga client ---> tgb server \n\n")
        ping_hup_file = "/tmp/pingdump_TE1234_" + self.tga_client['name'] + ".log"
        self.tga_client['tgsess'].execute(cmd_list6 % ping_hup_file)

        time.sleep(60)

        self.step.genInfo("\n\ncapture tcpdumplogs into file on both tgs \n\n")
        tcpdump_server = self.tgb_server['tgsess'].execute(cmd_list4 % self.tgb_server['name'])
        tcpdump_client = self.tga_client['tgsess'].execute(cmd_list4 % self.tga_client['name'])

        self.step.genInfo("\n\ncapture ping logs into file on both tga and print them \n\n")
        ping_client = self.tga_client['tgsess'].execute("cat %s" % ping_hup_file)
        self.step.genInfo(ping_client)

        self.step.genInfo("\n\nStop any vague tcpdump or iperf or ping processes\n\n")
        for tg in self.tgs_all:
            for cmd in cmd_list1:
                result = tg["tgsess"].execute(cmd)
                self.step.genInfo(result)
        time.sleep(2)

        return tcpdump_server, tcpdump_client, ping_client

    def analyseIcmpLogs(self, tcpdump_srv_side, tcpdump_client_side, ping_pkt_len_exp='8960', ipv6=False):
        self.step.genStep(
            "\n <<<<<<<<<<---------->>>>>>>>>>>\n !!!!   Analysing the tarffic  !!!!\n <<<<<<<<<<---------->>>>>>>>>>>\n")

        self.step.genInfo(
            "\n\n\n\t TG client  -----------  ECVA ============ sd-wan tunnel ============ ECVB  ----------- TG server \n"
            "\t %s MTU   ------------ %s MTU        %s Auto discover MTU       %s MTU ----------- %s MTU \n"
            "\t %s pkt len ------ping                                   ----------- %s ping len expected \n"
            % (
            self.tg_cli_mtu, self.client_wan0_mtu, self.expected_tunnel_mtu, self.server_wan0_mtu, self.tg_srv_mtu,
            int(ping_pkt_len_exp) -8, ping_pkt_len_exp))

        ping_server_side = []
        ping_client_side = []

        for line in tcpdump_srv_side.splitlines():
            if "ICMP echo" in line:
                # self.step.genInfo(line)
                ping_server_side.append(line)
            elif "ICMP6, echo" in line:
                # self.step.genInfo(line)
                ping_server_side.append(line)

        self.step.genStep("\n Dumping Ping Packets on Server side \n")
        self.step.genInfo(ping_server_side)

        # self.step.genStep("\n Dumping Packets on Client side \n")
        # for line in client_log.splitlines():
        #     # if ("(correct)" and "[mss") in line:
        #     if ("[mss" in line) and ("incorrect" not in line):
        #         self.step.genInfo(line)
        #         mss_client_side.append(line)
        #     elif "ICMP echo" in line:
        #         self.step.genInfo(line)
        #         ping_client_side.append(line)
        #     elif "ICMP6, echo" in line:
        #         self.step.genInfo(line)
        #         ping_client_side.append(line)

        assert_true(len(ping_server_side) > 0,
                    ("\n Alert :: No PING packets are captured, please check traffic on either side of TGs \n"))

        '''
            <redacted-ip> > <redacted-ip>: ICMP echo request, id 9, seq 1, length 8808
            <redacted-ip> > <redacted-ip>: ICMP echo reply, id 9, seq 1, length 8808
            <redacted-ip> > <redacted-ip>: ICMP echo request, id 9, seq 2, length 8808
            <redacted-ip> > <redacted-ip>: ICMP echo reply, id 9, seq 2, length 8808

            v6 


            PING <redacted-ip>(<redacted-ip>) 8952 data bytes
            8960 bytes from fddd:1e1a:7f98:a049::3: icmp_seq=1 ttl=62 time=2.19 ms
            8960 bytes from fddd:1e1a:7f98:a049::3: icmp_seq=2 ttl=62 time=1.61 ms
            8960 bytes from fddd:1e1a:7f98:a049::3: icmp_seq=3 ttl=62 time=1.74 ms
            8960 bytes from fddd:1e1a:7f98:a049::3: icmp_seq=4 ttl=62 time=1.66 ms
            8960 bytes from fddd:1e1a:7f98:a049::3: icmp_seq=5 ttl=62 time=1.47 ms
            8960 bytes from fddd:1e1a:7f98:a049::3: icmp_seq=6 ttl=62 time=1.52 ms
            8960 bytes from fddd:1e1a:7f98:a049::3: icmp_seq=7 ttl=62 time=1.65 ms

        '''

        for ping_pkt in ping_server_side:
            if ipv6:
                self.step.genInfo("checking for ipv6 ping packet\n #############$$$$$$ \n")

                actual_ping_pkt_len = int(
                    re.match(".*length: (\d{1,4}).*ICMP6, echo [request|reply].*", ping_pkt).group(1))
                pkt_pattern = 'length: ' + ping_pkt_len_exp
            else:
                self.step.genInfo("checking for ipv4 ping packet\n #############$$$$$$ \n")

                actual_ping_pkt_len = int(
                    re.match(".*ICMP echo [request|reply].*length (\d{1,4})", ping_pkt).group(1))
                pkt_pattern = 'length ' + str(ping_pkt_len_exp)

            self.step.genInfo(
                "\n\nPing Packet being analysed on server side ===>  \n \n %s \n\n ping pkt length observed is ==> %s  "
                % (ping_pkt, actual_ping_pkt_len))

            assert_true(pkt_pattern in ping_pkt, "Actual ping pkt length %s != %s Expected ping pkt length"
                        % (actual_ping_pkt_len, ping_pkt_len_exp))

    def sendUDPIperfTraffic(self, server_ip, port='9011', pkt_len='2365', ipv6=False):
        self.result = ""
        self.tgs_all = [self.tga_client, self.tgb_server]

        cmd_list1 = ['killall iperf3', 'killall tcpdump', 'rm -rf /tmp/tcpdumpTemp_TE1234*',
                     'rm -rf /tmp/pingdump_TE1234*']
        cmd_list2 = ['nohup timeout 120 tcpdump -i eth1 -s 0 -vvv  > %s &',
                     'nohup  timeout 120 tcpdump -ni eth1 -s 0 -vvvv > %s &']
        cmd_list3 = ['nohup  iperf3 -s -p ' + port + ' > %s &',
                     'nohup iperf3 -c ' + server_ip + ' -p ' + port + ' -u -l ' + pkt_len + ' -w 60K -t 100 > %s &']

        cmd_list4 = 'cat /tmp/tcpdumpTemp_TE1234_%s.log'
        cmd_list5 = 'cat /tmp/Iperf_TE1234_%s.log'
        # ipv6
        cmd_list7 = ['nohup  iperf3 -6 -s -p ' + port + ' > %s &',
                     'nohup iperf3 -6 -c ' + server_ip + ' -p ' + port + ' -u -l ' + pkt_len + ' -w 60K -t 100 > %s &']

        """iperf -c <redacted-ip> -p 9011 -u -l 2364 -w 60K -t 100  >> No crash
iperf -c <redacted-ip> -p 9011 -u -l 2365 -w 60K -t 100  >> No crash
iperf -c <redacted-ip> -p 9011 -u -l 2366 -w 60K -t 100  >> Crash Observed
iperf -c <redacted-ip> -p 9011 -u -l 2367 -w 60K -t 100  >> Crash Observed 
iperf -c <redacted-ip> -p 9011 -u -l 2368 -w 60K -t 100  >> No crash
iperf -c <redacted-ip> -p 9011 -u -l 2369 -w 60K -t 100  >> No crash"""

        if ipv6:
            self.step.genInfo("IPv6 is enabled and set to True ")
            self.step.genInfo("old iperf commnad : %s" % cmd_list3)
            self.step.genInfo("new iperf commnad : %s" % cmd_list7)
            cmd_list3 = cmd_list7

        self.step.genInfo("\n\nStop any vague tcpdump or iperf or iperf processes\n\n")
        for tg in self.tgs_all:
            for cmd in cmd_list1:
                result = tg["tgsess"].execute(cmd)
                self.step.genInfo(result)
        time.sleep(2)

        self.step.genInfo("\n\nStart tcpdump on both tgs \n\n")
        for tg, cmd in zip(self.tgs_all, cmd_list2):
            hup_file = "/tmp/tcpdumpTemp_TE1234_" + tg['name'] + ".log"
            result = tg["tgsess"].execute(cmd % hup_file)
            self.step.genInfo(result)
        time.sleep(2)

        self.step.genInfo("\n\nStart iperf on both tgs \n\n")
        for tg, cmd in zip(self.tgs_all[::-1], cmd_list3):
            iperf_log_file = "/tmp/Iperf_TE1234_" + tg['name'] + ".log"
            result = tg["tgsess"].execute(cmd % iperf_log_file)
            time.sleep(2)
            self.step.genInfo(result)

        time.sleep(120)

        self.step.genInfo("\n\ncapture tcpdumplogs into file on both tgs \n\n")
        tcpdump_server = self.tgb_server['tgsess'].execute(cmd_list4 % self.tgb_server['name'])
        tcpdump_client = self.tga_client['tgsess'].execute(cmd_list4 % self.tga_client['name'])

        self.step.genInfo("\n\ncapture iperf3 into file on both tgs and print them \n\n")
        iperf_server = self.tgb_server['tgsess'].execute(cmd_list5 % self.tgb_server['name'])
        self.step.genInfo(iperf_server)
        iperf_client = self.tga_client['tgsess'].execute(cmd_list5 % self.tga_client['name'])
        self.step.genInfo(iperf_client)

        self.step.genInfo("\n\nStop any vague tcpdump or iperf or ping processes\n\n")
        for tg in self.tgs_all:
            for cmd in cmd_list1:
                result = tg["tgsess"].execute(cmd)
                self.step.genInfo(result)
        time.sleep(2)

        return tcpdump_server, tcpdump_client, iperf_server, iperf_client

    def analyseUDPIperfLogs(self, tcpdump_srv_side, tcpdump_client_side, server_ip, port='9011',expected_udp_pkt_len='2365'):

        self.step.genStep(
            "\n <<<<<<<<<<---------->>>>>>>>>>>\n !!!!   Analysing the tarffic  !!!!\n <<<<<<<<<<---------->>>>>>>>>>>\n")

        self.step.genInfo(
            "\n\n\n\t TG client  -----------  ECVA ============ sd-wan tunnel ============ ECVB  ----------- TG server \n"
            "\t %s MTU   ------------ %s MTU        %s Auto discover MTU       %s MTU ----------- %s MTU \n"
            "\t %s pkt len   ------------ UDP            TUNNEL                 ----------- %s UDP pkt len expected\n\n\n"
            % (
            self.tg_cli_mtu, self.client_wan0_mtu, self.expected_tunnel_mtu, self.server_wan0_mtu, self.tg_srv_mtu,
            expected_udp_pkt_len, expected_udp_pkt_len))

        udp_server_side = []

        '''
        23:53:08.504577 IP (tos 0x0, ttl 62, id 0, offset 0, flags [DF], proto UDP (17), length 32)
            10.8.141.20.55909 > 10.8.145.20.9011: [udp sum ok] UDP, length 4
            
        23:53:08.506301 IP (tos 0x0, ttl 62, id 1, offset 0, flags [DF], proto UDP (17), length 2393)
            10.8.141.20.55909 > 10.8.145.20.9011: [udp sum ok] UDP, length 2365
        23:53:08.523940 IP (tos 0x0, ttl 62, id 2, offset 0, flags [DF], proto UDP (17), length 2393)
            10.8.141.20.55909 > 10.8.145.20.9011: [udp sum ok] UDP, length 2365
        23:53:08.542823 IP (tos 0x0, ttl 62, id 3, offset 0, flags [DF], proto UDP (17), length 2393)
            10.8.141.20.55909 > 10.8.145.20.9011: [udp sum ok] UDP, length 2365
        23:53:08.560850 IP (tos 0x0, ttl 62, id 4, offset 0, flags [DF], proto UDP (17), length 2393)
            10.8.141.20.55909 > 10.8.145.20.9011: [udp sum ok] UDP, length 2365
        23:53:08.578933 IP (tos 0x0, ttl 62, id 5, offset 0, flags [DF], proto UDP (17), length 2393)
            10.8.141.20.55909 > 10.8.145.20.9011: [udp sum ok] UDP, length 2365
        23:53:08.596869 IP (tos 0x0, ttl 62, id 6, offset 0, flags [DF], proto UDP (17), length 2393)
            10.8.141.20.55909 > 10.8.145.20.9011: [udp sum ok] UDP, length 2365
            '''

        for line in tcpdump_srv_side.splitlines():
            if (server_ip in line) and (port in line) and ("[udp sum ok] UDP, length" in line):
                udp_server_side.append(line)

        self.step.genStep("\n Dumping UDP Iperf Packets on Server side \n")
        self.step.genInfo(udp_server_side)

        assert_true(len(udp_server_side[1::]) > 0,
                    ("\n Alert :: No TCP/iperf packets are captured, please check traffic on either side of TGs \n"))

        for udp_pkt in udp_server_side[1::]:
            actual_udp_len = int(re.match(".*UDP, length (\d{1,4})", udp_pkt).group(1))
            self.step.genInfo(
                "\n\nUDP Packet being analysed on server side ===>  \n \n %s \n\n packet len observed is ==> %s  "
                % (udp_pkt, actual_udp_len))
            assert_true('UDP, length ' + expected_udp_pkt_len in udp_pkt,
                        "Actual UDP pkt length %s != %s Expected UDP pkt len"
                        % (actual_udp_len, expected_udp_pkt_len))
