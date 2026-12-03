import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_dns_proxy,
    pytest.mark.test_tc22_dns_malform_response_CFD_VXOA_73639_TE_1367
]
class testTc22DnsMalformResponseCfdVxoa73639Te1367(SystemVxoaDNSProxyTemp, TestCase):
    '''
        TE-1367:    Malformed DNS response packets with DNS Proxy
        CFD JIRA:   VXOA-73639 EC-XL-P experienced an unexpected crash and subsequent reboot
        author:     Pavan

        Topology:

             ^^^^^^^^^^^^^^^^^^^                   ___________
            |    WANEM         |----------------- | ECVC DUT |------------------TGC client
            ^^^^^^^^^^^^^^^^^^^^                  -----------
            DNS Server Response                                                 DNS Query
            Emulated  through Scapy                                            Emulated  through Scapy

        Testcase:   Malformed DNS response packets with DNS Proxy

        Test steps:
            1.TGC installed with scapy connected to lan interface of DUT to act as DNS client
            2.WANEM installed with scapy connected to wan interface of DUT to act as DNS Server
            3.lo1 interface is configured on DUT with any random IP (<redacted-ip> in this example) and Firewall mode ise set to Stateful +SNAT  for the wan interface connected to WANEM
            4. DNS Proxy is configured with lo1 interface on DUT ,  WANEM wan IP is set as the DNS Server for all *.com domains and Public DNS Server <redacted-ip> for all other domains
            5.DNS query from scapy  on TG will reach DUT lan0 and breakout over the wan interface to reach the WANEM IP where DNS server response is also  emulated using scapy packet after the request is received
            6.When DNS Packet from TG client is sent and flows are filtered with Port 53 UDP and IP as lo1 IP on the flow details page we will see 2 flows getting created i.e  from TG->lo1 and the other from lo1->wanem IP
            7.After both the request and response are sent the malformed DNS packet counters can be checked to see if it has incremented

                     admin@skumar-ecvc:~# tunbug -t g D

                     ### DNS Parser Err stats
                       Invalid qname label length  : 0
                       Token str length invalid    : 0
                       name length out of bound    : 0
                       Invalid token str_1         : 0
                       Invalid token str_2         : 0
                       Invalid token str_3         : 0
                       Bad qname offset            : 0
                       qname offset out of bound   : 0
                       Name length zero            : 0
                       Assert qname bad offset     : 0
                       Assert qname bad ind nlen   : 0
                       Assert qname ind used nlen  : 0
                       Assert qname invalid length : 0
                       Rec update invalid namelen  : 0
                       DNS invalid query count     : 3 >>>> increment

        Supported VXOA version: NA
        Feature:                DNS,DPI
        Keyword:                DNS,DPI
        Category/Group:         test_tc22_dns_malform_response_CFD_VXOA_73639_TE_1367, systemtest_vxoa_dns_proxy
    '''

    def init(self):
        self.dns_port = '53'
        self.tgs_name = ['autofeat1-tgc']
        # self.tgc = self.tgs[0]
        # self.wanem = self.tgs[1]
        self.flow_count = 1
        self.sp = self.sps[2]
        self.file_names = self.drive_data['file_name_TE_1367']
        self.loopback_ip_te_1367 = self.drive_data['loopback_ip_te_1367']
        self.loopback_interface = 'lo5'
        self.wanemsession = createWanemCliSession()
        # self.tgc_filename = self.drive_data['tgc_filename']

    def test_tc22_dns_malform_response_CFD_VXOA_73639_TE_1367(self):
        self.tgc = self.tgs[0]
        self.wanem = self.wanemsession.session
        self.step.genStep("TE-1376:    DPI status match of malformed DNS queries")

        self.copy_files(os.path.dirname(__file__) + '/' + self.file_names[0], self.tgc['login'], self.tgc['password'], self.tgc['mgmt_addr'],
                        self.file_names[0])
        self.copy_files(os.path.dirname(__file__) + '/' + self.file_names[1], self.wanem['login'], self.wanem['password'],
                        self.wanem['mgmt_addr'],self.file_names[1])
        self.scapy_file_permission()

        self.__addloopback([self.sp], interface=self.loopback_interface, ip=self.loopback_ip_te_1367[0].split("/")[0], mask='32', label="", zone=0)

        self.step.genStep("Configure DNS proxy settings")
        self.setdnsproxy(sps=[self.sp],loopback=self.loopback_interface,serverA_addr=self.tb_params['WANEM_DPIP3'], serverB_addr=self.dnsserversB_addr[0], serverA_domains='*.com')
        self.step.genStep("Configured DNS proxy")
        time.sleep(30)  # sometime it takes time for dns process to start


        self.step.genInfo("Add route to appliance loopback on wanem")
        cmd = f"ip route add {self.loopback_ip_te_1367[0]} via {self.tb_params['SP3_APPIP']}"
        self.step.genInfo(cmd)
        result = self.wanemsession.execute(cmd)
        self.step.genInfo(result)

        spsession = self.spsession[self.sp['name']]
        self.step.genStep("Capture DNS invalid query count before sending malformed DNS response")
        tunbug_tgD_bfr = spsession.execute("tunbug -t g D")
        tunbug_tgD_bfr_res = re.findall('DNS invalid query count.*:\s+(\d+)', tunbug_tgD_bfr)


        self.step.genStep("Reset Flows")
        self.resetFlows()

        self.step.genStep("Send DNS Query packet from TGC to WANEM \n DNS query TGC ---ECV B (DNS Proxy)---> Wanem DNS Server")
        dns_query_pkt = f"python3 {self.file_names[0]}  {self.tb_params['autofeat1-tgc-eth1']}  {self.tb_params['WANEM_DPIP3']}"
        self.step.genInfo(dns_query_pkt)
        res = self.tgc['tgsess'].execute(dns_query_pkt)

        time.sleep(5)

        self.step.genStep("Get flow details from appliance")
        flows = applianceGetBySp(RestURL.FLOWS_LAST5 , self.sp)['flows']
        dst_ip_1 = self.loopback_ip_te_1367[0].split("/")[0]

        self.step.genInfo("Get source port from flow details")
        found_flow = \
        [x for x in flows if self.dns_port in str(x[17]) and 'Dns' in str(x[3]) and sorted([dst_ip_1,self.tb_params['WANEM_DPIP3'] ]) == sorted([x[9], x[16]])][0]
        assert len(found_flow)>0, "Flow not found"
        dport = found_flow[10]

        self.step.genStep("Send Malformed DNS Response packet from Wanem to TGC \n DNS Response Wanem DNS Server ---ECV B (DNS Proxy)---> TGC")

        dns_resp_pkt = f"python {self.file_names[1]}  {self.tb_params['WANEM_DPIP3']} {dst_ip_1} {dport}"
        self.step.genInfo(dns_resp_pkt)
        res = self.wanemsession.execute(dns_resp_pkt)
        self.step.genInfo(res)

        self.step.genStep("verify DNS invalid query count is incremented")
        tunbug_tgD_after = spsession.execute("tunbug -t g D")
        tunbug_tgD_after_res = re.findall('DNS invalid query count.*:\s+(\d+)', tunbug_tgD_after)
        assert_true(int(tunbug_tgD_bfr_res[0]) < int(tunbug_tgD_after_res[0]), "DNS invalid query count is not incrementing as per CFD VXOA-73639  pls check")

    def tearDown(self):
        self.step.genStep("TE-1367 - Tear Down ")
        self.step.genInfo("===========================================================================")

        self.disablednsproxy([self.sp])

        self.step.genInfo("Remove loopback interface")
        rest_url = RestURL.LOOPBACK + "/%s" % self.loopback_interface
        try:
            applianceRestDeleteBySp(rest_url, self.sp)
        except Exception as e:
            logging.info("Exception while deleting loopback %s on appliance %s" %
                         (self.loopback_ip_te_1367[0], self.sp['name']))

        self.step.genInfo("Delete route to appliance loopback on wanem")
        cmd = f"ip route del {self.loopback_ip_te_1367[0]} via {self.tb_params['SP3_APPIP']}"
        self.step.genInfo(cmd)
        result = self.wanemsession.execute(cmd)
        self.step.genInfo(result)


    def copy_files(self, file, username, password, server_ip, dst_path):
        scp_cmd = 'sshpass -p %s scp -o UserKnownHostsFile=/dev/null -o StrictHostKeyChecking=no ' % password
        self.step.genInfo('Copying file %s to host %s !' % (file.split("/")[-1], server_ip))
        count = 0
        while count <= 2:
            res = os.system(scp_cmd + '%s  %s@%s:%s' % (file, username, server_ip, dst_path))
            # res = os.system(scp_cmd + os.path.dirname(os.path.abspath(__file__)) + '/%s  %s@%s:%s' % (
            # file, username, server_ip, dst_path))
            if not res:
                self.step.genInfo('Copying file %s to host %s done!' % (file.split("/")[-1], server_ip))
                return 1
            else:
                self.step.genWarning(
                    "ERROR: File %s could not be copied to host %s | Iteration %s " % (
                    file.split("/")[-1], server_ip, count))
                time.sleep(2)
                count += 1

    def scapy_file_permission(self):
        self.step.genInfo("change permisions  files %s " %self.file_names[0])
        self.step.genInfo("chmod 777 %s" %self.file_names[0])
        result = self.tgc['tgsess'].execute("chmod 777 /root/" +self.file_names[0])
        self.step.genInfo(result)
        self.step.genInfo("ls -lrt  %s" %self.file_names[0])
        result = self.tgc['tgsess'].execute("ls -lrt  /root/" +self.file_names[0])
        self.step.genInfo(result)

        self.step.genInfo("change permisions  files %s " %self.file_names[1])
        self.step.genInfo("chmod 777 %s" %self.file_names[1])
        result = self.wanemsession.execute("chmod 777 /root/" +self.file_names[1])
        self.step.genInfo(result)
        self.step.genInfo("ls -lrt  %s" %self.file_names[1])
        result = self.wanemsession.execute("ls -lrt  /root/" +self.file_names[1])
        self.step.genInfo(result)

    def __addloopback(self, sps, interface, ip, mask, label="", zone=0):
        loopback_data = {interface: {"admin": 'true', "ipaddr": ip, "nmask": mask, "label": label, "zone": zone}}
        list(map(lambda x: appliancePostBySp(RestURL.LOOPBACK, loopback_data, x), sps))