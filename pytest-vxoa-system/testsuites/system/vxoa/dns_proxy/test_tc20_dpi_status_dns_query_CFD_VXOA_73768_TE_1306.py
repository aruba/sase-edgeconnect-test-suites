import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_dns_proxy,
    pytest.mark.test_tc20_dpi_status_dns_query_CFD_VXOA_73768_TE_1306
]
class testTc20DpiStatusDnsQueryCfdVxoa73768Te1306(SystemVxoaDNSProxyTemp, TestCase):
    '''
        TE-1306:    DPI status match of malformed DNS queries
        CFD JIRA:   VXOA-73768 tunneld crashed in DNS parsing code --- <redacted-ip>_94890
        author:     Pavan

        Topology:

             ^^^^^^^^^^^^^^^^^^^                   ___________
            |    Internet      |----------------- | ECVB DUT |------------------TGB client / Scapy
            ^^^^^^^^^^^^^^^^^^^^                  -----------
            Public DNS <redacted-ip>                                    DNS Query

        Testcase:    DPI status match of malformed DNS queries

        Test steps:
            1.TG installed with scapy connected to lan interface of DUT
            2./etc/resplv.conf in TG should point to the public DNS server <redacted-ip> reachable through lan0 of DUT as gateway
            3.DNS query from scapy will reach DUT lan0 and breakout over the internet label interface to reach the public DNS server
            4.Malformed DNS packets would be generated from TG towards the DUT usng python scripts  with scapy DNS library .
            5.The malformed packets will have incorrect values of some of the fields in the query notably :-
                    qr - should be 0 for  a valid query pkt
                    qdcount - should be 1 for valid query pkt
                    opcode - should be 0 for valid query pkt
                    aa - should be 0 for valid query pkt
                    ra - should be set to 0 in valid query pkt
                    z - should be set to 0 in valid query pkt

        Supported VXOA version: NA
        Feature:                DNS,DPI
        Keyword:                DNS,DPI
        Category/Group:         test_tc20_dpi_status_dns_query_CFD_VXOA_73768_TE_1306, systemtest_vxoa_dns_proxy
    '''

    def init(self):
        self.port = '53'
        self.tgs_name = ['autofeat1-tgc', 'autofeat1-tga']
        self.flow_count = 1
        self.sp = self.sps[2]
        self.tgc_filename = self.drive_data['tgc_filename']
        self.resolv_filename = self.drive_data['resolv_filename']
        self.domain_names = self.drive_data['domain_names']
        self.overlay_name_1 = "Test"
        self.overlay_name_2 = "Default"
        self.tgc_ip = self.tb_params['TG2_DPIP']
        self.dns_server_ip = (lab_credentials.get('ip_0385'))
        self.success_msgs = ['True','False']
        self.catchall = self.drive_data['overlays'][0]
        self.apply_overlays = {self.catchall: None}
        self.protection_profile_name= self.drive_data['protection_profile'][0]
        self.conforming_args = "python3 " + self.tgc_filename[1] + " " + self.dns_server_ip + " "+self.drive_data['valid_dns_packet_args'][0]+" "+self.drive_data['domain_names'][0]
        self.non_conforming_args = "python3 "+self.tgc_filename[1]+" "+self.dns_server_ip+" "+self.drive_data['invalid_dns_packet_args'][0]

        self.dns_dict = {
            #"qr": 0,  # Query (0) | 1 is for non conformance
            #"opcode": 0,  # Standard query (0) >2 | 1 is for non conformance
            "aa": 0,  # Not authoritative | 1 is for non conformance
            #"tc": 0,  # Not truncated | 1 is for non conformance *
            #"rd": 1,  # Recursion desired  | 1 is for non conformance *
            #"ra": 0,  # Recursion not available | 1 is for non conformance
            #"z": 0,  # Reserved | 1 is for non conformance **
            #"rcode": 0,  # No error | 1 is for non conformance
            "qdcount": 1,  # Number of questions  | >2  is for non conformance
            "ancount": 0,  # Number of answers | 1 is for non conformance
            "nscount": 0,  # Number of authority records | 1 is for non conformance
            "arcount": 0  # Number of additional recordsrd | 1 is for non conformance
            # "qd": DNSQR(
            #     qname="www.facebook.com",  # Domain name to query
            #     qtype="A",  # Query type A (IPv4 address)
            #     qclass="IN"  # Query class IN (Internet)
            # )
        }

    def test_tc20_dpi_status_dns_query_CFD_VXOA_73768_TE_1306(self):

        self.step.genStep("TE-1306:    DPI status match of malformed DNS queries")
        self.applyOverlays()
        self.tgc = self.tgs[0]
        self.take_backup_of_resolv_conf()
        self.copy_files(os.path.dirname(__file__) + '/' + self.tgc_filename[0], self.tgc['login'], self.tgc['password'], self.tgc['mgmt_addr'],
                        self.resolv_filename[0])
        self.copy_files(os.path.dirname(__file__) + '/' + self.tgc_filename[1], self.tgc['login'], self.tgc['password'],
                        self.tgc['mgmt_addr'],self.tgc_filename[1])
        self.scapy_file_permission()

        self.step.genStep("Reset Flows")
        self.resetFlows()
        self.step.genStep("Create Protection profile so that DPI is enabled")
        self.nepk_id = self.getApplianceID(sps=self.sps[2])
        self.add_protection_profile(name=self.protection_profile_name,sp=self.nepk_id)
        time.sleep(20)
        self.step.genStep("Add Security map data to allow traffic")
        self.add_security_map(sps=self.sps[2])
        time.sleep(120)

        self.step.genStep("Testcase -1 : Conforming DNS Packet")
        self.step.genInfo("python scapy script invoked with CONFORMANCE values : %s \n" % self.conforming_args)
        res = self.tgc['tgsess'].execute(self.conforming_args)
        self.step.genInfo(res)

        assert_true("src       = "+self.tgc_ip in res)
        assert_true("dst       = "+self.dns_server_ip in res)
        assert_true("###[ DNS ]###" in res)
        assert_true("Sent 1 packets." in res)

        self.step.genStep("wait for the flow to stop and get populated")
        time.sleep(125)
        details_all = self.getFlowDetailRest(self.tgc_ip, self.dns_server_ip, self.port, self.sps[2])

        self.step.genInfo(res)

        self.step.genInfo("Field : DPI verification enforced\n\t\t\tExpected : %s \n\t\t\tActual : %s \n" % (
            self.success_msgs[0], details_all['AVC/DNS']['DPI']['DPI verification enforced']))
        assert_equal(self.success_msgs[0], details_all['AVC/DNS']['DPI']['DPI verification enforced'])

        self.step.genInfo("Field : DPI complete\n\t\t\tExpected : %s \n\t\t\tActual : %s \n" % (
            self.success_msgs[0], details_all['AVC/DNS']['DPI']['DPI complete']))
        assert_equal(self.success_msgs[0], details_all['AVC/DNS']['DPI']['DPI complete'])

        self.step.genInfo("Field : DPI evaluation done\n\t\t\tExpected : %s \n\t\t\tActual : %s \n" % (
            self.success_msgs[0], details_all['AVC/DNS']['DPI']['DPI evaluation done']))
        assert_equal(self.success_msgs[0], details_all['AVC/DNS']['DPI']['DPI evaluation done'])

        self.step.genInfo("Field : DPI Application match\n\t\t\tExpected : %s \n\t\t\tActual : %s \n" % (
            self.success_msgs[0], details_all['AVC/DNS']['DPI']['DPI Application match']))
        assert_equal(self.success_msgs[0], details_all['AVC/DNS']['DPI']['DPI Application match'])


        self.step.genStep("Tescase -2.X : NON- Conforming DNS Packet")

        conformance_list = self.conforming_args.split(" ")
        non_conformance_list = self.non_conforming_args.split(" ")
        current_scapy_with_args = []
        self.resetFlows()
        for i, (key, value),dom_name in zip(range(3, int(len(conformance_list))), self.dns_dict.items(), self.domain_names[1:]):
            self.step.genStep("Reset Flows")
            self.resetFlows()

            current_scapy_with_args = conformance_list.copy()
            self.step.genInfo("The OLD scapy command with CONFORMANCE values were: %s "%(" ".join(current_scapy_with_args)))
            current_scapy_with_args[i] = non_conformance_list[i]
            current_scapy_with_args[8] = dom_name
            scapy_cmd = " ".join(current_scapy_with_args)

            self.step.genInfo("The NEW scapy command with NON-CONFORMANCE values are : %s \n"%scapy_cmd)
            res = self.tgc['tgsess'].execute(scapy_cmd)

            assert_true("src       = " + self.tgc_ip in res)
            assert_true("dst       = " + self.dns_server_ip in res)
            assert_true("###[ DNS ]###" in res)
            assert_true("Sent 1 packets." in res)

            self.step.genStep("wait for the flow to stop and get populated")
            time.sleep(35)
            details_all = self.getFlowDetailRest(self.tgc_ip, self.dns_server_ip, self.port, self.sps[2],deformed_packet=True)
            self.step.genInfo(res)

            self.step.genInfo("Python scapy command for reference and dedbugging only : %s \n"%scapy_cmd)
            self.step.genStep("Testcase -2.%s : NON- Conforming DNS Packet " %(i-2))
            self.step.genStep("Test Scenario:  \nDNS field being changed is %s \n\t conformance value is %s\n\t Non conformance value being tried is %s " % (
                    key, value, current_scapy_with_args[i]))

            self.step.genInfo("Field : DPI verification enforced\n\t\t\tExpected : %s \n\t\t\tActual : %s \n" % (
                self.success_msgs[0], details_all['AVC/DNS']['DPI']['DPI verification enforced']))
            assert_equal(self.success_msgs[0], details_all['AVC/DNS']['DPI']['DPI verification enforced'])

            self.step.genInfo("Field : DPI complete\n\t\t\tExpected : %s \n\t\t\tActual : %s \n" % (
                self.success_msgs[0], details_all['AVC/DNS']['DPI']['DPI complete']))
            assert_equal(self.success_msgs[0], details_all['AVC/DNS']['DPI']['DPI complete'])

            self.step.genInfo("Field : DPI evaluation done\n\t\t\tExpected : %s \n\t\t\tActual : %s \n" % (
                self.success_msgs[0], details_all['AVC/DNS']['DPI']['DPI evaluation done']))
            assert_equal(self.success_msgs[0], details_all['AVC/DNS']['DPI']['DPI evaluation done'])

            # try:
            self.step.genInfo("Field : DPI Application match\n\t\t\tExpected : %s \n\t\t\tActual : %s \n" % (
                self.success_msgs[1], details_all['AVC/DNS']['DPI']['DPI Application match']))
            assert_equal(self.success_msgs[1], details_all['AVC/DNS']['DPI']['DPI Application match'])
            # except Exception as e:
            #     self.step.genWarning("Exception: %s" % e)

        '''
        ip_layer=IP(dst='<redacted-ip>')
udp_layer=UDP(sport=RandShort(), dport=53)
dns_layer = DNS(
    #id=0x1234,     # Identifier for the DNS request
    qr=0,          # Query (0)
    opcode=0,      # Standard query (0)
    aa=0,          # Not authoritative
    tc=0,          # Not truncated
    rd=1,          # Recursion desired
    ra=0,          # Recursion not available
    z=0,           # Reserved
    rcode=0,       # No error
    qdcount=1,     # Number of questions
    ancount=0,     # Number of answers
    nscount=0,     # Number of authority records
    arcount=0,     # Number of additional records
    qd=DNSQR(
        qname="www.facebook.com",  # Domain name to query
        qtype="A",          # Query type A (IPv4 address)
        qclass="IN"         # Query class IN (Internet)
    )
)
dns_query_packet=ip_layer / udp_layer / dns_layer
dns_query_packet.show()
send(dns_query_packet)

[root@autofeat1-tgc ~]#  python3 p.py '<redacted-ip>' 0 0 0 0 1 0 0 0 1 0 0 0 "www.facebook.com" "A" "IN"
###[ IP ]###
  version   = 4
  ihl       = None
  tos       = 0x0
  len       = None
  id        = 1
  flags     =
  frag      = 0
  ttl       = 64
  proto     = udp
  chksum    = None
  src       = <redacted-ip>
  dst       = <redacted-ip>
  \options   \
###[ UDP ]###
     sport     = <RandShort>
     dport     = domain
     len       = None
     chksum    = None
###[ DNS ]###
        id        = 0
        qr        = 0
        opcode    = QUERY
        aa        = 0
        tc        = 0
        rd        = 1
        ra        = 0
        z         = 0
        ad        = 0
        cd        = 0
        rcode     = ok
        qdcount   = 1
        ancount   = 0
        nscount   = 0
        arcount   = 0
        \qd        \
         |###[ DNS Question Record ]###
         |  qname     = 'www.facebook.com.'
         |  qtype     = A
         |  qclass    = IN
        an        = None
        ns        = None
        ar        = None

.
Sent 1 packets.
[root@autofeat1-tgc ~]#
        '''

    def getFlowDetailRest(self, src_ip, dst_ip, port, sp,deformed_packet=False):
        """
        Get flow details from rest api by specifying src/dst ip and port.
        :param src_ip:
        :param dst_ip:
        :param port:
        :param sp:
        :return:
        """
        self.step.genStep("Get flow details(src: %s, dst: %s, port: %s)." % (src_ip, dst_ip, port))
        flows = applianceGetBySp(RestURL.ENDED_FLOWS % "5m", sp)['flows']
        self.step.genInfo(flows)
        if deformed_packet:
            flow = \
                [x for x in flows if
                 port in [str(x[10]), str(x[17])] and x[28] == 'None' and sorted([src_ip, dst_ip]) == sorted(
                     [x[9], x[16]])][
                    0]
        else:
            flow = \
                [x for x in flows if
                 port in [str(x[10]), str(x[17])] and sorted([src_ip, dst_ip]) == sorted([x[9], x[16]])][
                    0]
        details = {}
        raw_info = applianceGetBySp(RestURL.FLOW_DETAILS2 % (flow[0], flow[1]), sp)
        for info in raw_info:
            for tab in list(info.keys()):
                tab = str(tab).strip()
                details[tab] = {}
                for sec in list(info[tab].keys()):
                    sec = str(sec).strip()
                    details[tab][sec] = {}
                    for dtl in info[tab][sec]:
                        for key in list(dtl.keys()):
                            details[tab][sec][str(key).strip()] = ' '.join(str(dtl[key]).replace('<br>', ' ').split())
        self.step.genInfo("Flow Detail Rest info: %s" % details)
        return details

    def tearDown(self):
        self.step.genStep("TE-1306 - Tear Down ")
        self.step.genInfo("===========================================================================")
        # self.take_backup_of_resolv_conf(backup=False)
        # self.gms_rest.removeApplyOverlay()
        # self.step.genStep("wait for 120 seconds for orchestration")
        # time.sleep(120)
        # self.step.genStep("orchestration completed")
        self.delete_security_map(sps=self.sps[2])
        time.sleep(30)
        self.delete_protection_profile(sp=self.nepk_id)

    def take_backup_of_resolv_conf(self, backup=True):
        for tg in [self.tgc]:
            if backup:
                self.step.genInfo("take backup of /etc/resolv files on %s " % tg['name'])
                result = tg['tgsess'].execute("yes | mv /etc/resolv.conf /etc/resolv.conf_bkp_TE_1306")
            else:
                self.step.genInfo("Restore backed up /etc/resolv files on %s " % tg['name'])
                result = tg['tgsess'].execute("yes | mv /etc/resolv.conf_bkp_TE_1306 /etc/resolv.conf ")
                result3 = tg['tgsess'].execute("cat /etc/resolv.conf")
                self.step.genInfo(result3)
            self.step.genInfo(result)
            self.step.genInfo(" checking resolv.conf on %s \n" % tg['name'])
            result2 = tg['tgsess'].execute("ls -lrt /etc/resolv.conf*")
            self.step.genInfo(result2)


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
        self.step.genInfo("change permisions  files %s " %self.tgc_filename[1])
        self.step.genInfo("chmod 777 %s" %self.tgc_filename[1])
        result = self.tgc['tgsess'].execute("chmod 777 /root/" +self.tgc_filename[1])
        self.step.genInfo(result)
        self.step.genInfo("ls -lrt  %s" %self.tgc_filename[1])
        result = self.tgc['tgsess'].execute("ls -lrt  /root/" +self.tgc_filename[1])
        self.step.genInfo(result)

    def applyOverlays(self):
        """
        Apply overlays to appliances
        """
        overlays = self.gms_rest.getOverlays()
        for ol, nepk in list(self.apply_overlays.items()):
            id = None if ol == None else [x for x in overlays if x['name'] == ol][0]['id']
            if nepk != None:
                app_rest = getGmsRestSession(GmsRestURL.APPLIANCE)
                for i, ne in enumerate(nepk):
                    nepk[i] = [x for x in app_rest if x['hostName'].lower().endswith(ne)][0]['id']
            self.gms_rest.addApplyOverlays(nepk=nepk, overlayid=id)

    def delete_protection_profile(self,sp):
        self.step.genStep("Deleting Security Profile Data")
        data={"profiles":[],"profileMaps":[]}
        postGmsRestSession(GmsRestURL.PROTECTION_PROFILE % sp,data)

    def add_protection_profile(self,name,sp):
       data= {
            "profiles": [
                {
                    "self": 0,
                    "aggr_age_time": 20,
                    "blacklist": "",
                    "blacklist_time": 900,
                    "comment": "",
                    "discard_non_syn_tcp": False,
                    "dpi_app_verify": True,
                    "embryonic_time": 30,
                    "enable": True,
                    "ftp_bounce_attack": True,
                    "ftp_fake_client_attack": True,
                    "icmp_verify": True,
                    "ip6_extension_deny": "",
                    "ip_option_deny": "",
                    "is_asymmetric": False,
                    "preset_threshold_type": "",
                    "profile_name": "test",
                    "rst_verify": True,
                    "spoof_check": False,
                    "strict_3way_tcp": False,
                    "tcp_oow_drop": False,
                    "udp_verify": True,
                    "whitelist": ""
                }
            ],
            "profileMaps": [
                {
                    "zone_id": 0,
                    "profile_name": name
                }
            ]
        }
       postGmsRestSession(GmsRestURL.PROTECTION_PROFILE % sp, data)


    def add_security_map(self,sps):
        self.step.genInfo("Adding security map")
        data={
              "data": {
                "map1": {
                  "0_0": {
                    "prio": {
                      "10": {
                        "match": {
                          "application": "Dns"
                        },
                        "misc": {
                          "rule": "enable",
                          "logging": "disable",
                          "logging_priority": 0
                        },
                        "comment": "",
                        "gms_marked": False,
                        "set": {
                          "action": "allow"
                        }
                      },
                      "65535": {
                        "match": {
                          "acl": ""
                        },
                        "misc": {
                          "rule": "enable",
                          "logging": "disable",
                          "logging_priority": 0
                        },
                        "comment": "",
                        "gms_marked": False,
                        "set": {
                          "action": "allow"
                        }
                      }
                    }
                  }
                }
              },
              "options": {
                "merge": False,
                "templateApply": False
              }
            }
        appliancePostBySp(RestURL.SECURITY_MAPS, data, sps)

    def delete_security_map(self,sps):
        self.step.genStep("Deleting security map data as tearDown process")
        orig_smap = {
                "data": {
                    "map1": {}
                },
                "options": {
                    "merge": False,
                    "templateApply": False
                }
            }
        appliancePostBySp(RestURL.SECURITY_MAPS, orig_smap, sps)

    def getApplianceID(self, sps):
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        nepk_id=''
        mgmt_ip = sps['mgmt_addr']
        for app in appliances:
            if mgmt_ip == app['IP']:
                nepk_id=app['id']
                break
        self.step.genInfo("Appliance Nepk ids are {}.".format(nepk_id))
        return nepk_id