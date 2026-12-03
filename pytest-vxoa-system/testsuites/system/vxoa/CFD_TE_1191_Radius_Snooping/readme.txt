    TE-1191:    Tunneld hangs and crashes while snooping RADIUS packets with improper attribute length values
                VXOA-69531 Appliance rebooted due to process tunneld in non-responsive <redacted-ip>_94654
                Setup file for testcases automation scripts.
    author:     pavan
    Topology:
                TGA[client] ------------------------ ECVA------------wanem-------------ECVB------------------------TGB[Server]
                Run Radius                                                                                          Run radius
                client utility                                                                                     sever utility
                eth1 IP:<redacted-ip>             Lan0 IP:<redacted-ip>                 Lan0 IP:<redacted-ip>         eth1 IP:<redacted-ip>

    Test steps:
                1. The above topology will be used
                2. The custom client scripts will be used on TG-A to emulate Radius client
                3. The custom server script  will be used on TG-B to emulate Radius server
                4. The IP addressing indicated on the lan side of DUTs and TGs has to be used exactly as  shown in the image,
                   this is because the custom script uses the same .
                5. There are 3 client side utilities (compiled c scripts) which are for generating pkts with malformed attribute,
                   attribute length =0, and incorrect attribute length respectively.
                   There is another client side utility for valid pkts which will be used for verification.
                   These need to be used on TG-A
                6. There is a Server side utility that will emulate the Radius CPPM server when launched
                7. Custom Template file needs to copied to appliance (DUT) for radius snooping to happen

    Supported VXOA version: 9.2.0+
    Feature:                Radius Snooping
    Keyword:                Radius Snooping
    Category/Group:         test_CFD_TE_1191_VXOA_69531_radius_snooping

  PR						:https://git.example.com/projects/SQA/repos/vxoa-system/pull-requests/785/overview
  Pass logs				:https://jenkins.example.com/job/example-job/
	Testcase/Group Name/s	:test_CFD_TE_1191_VXOA_69531_radius_snoopingSuite
	Name                    :py3_VXOA_Test_System_9.2_Radius_Snooping_CFD
	Testbed Name			:https://jira.example.com/wiki/spaces/HI/pages/576716945/pvx100systest6