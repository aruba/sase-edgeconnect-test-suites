URL=(8x8.vc www.intuit.com www.salesforce.com www.skype.com zendesk.com a.slack-edge.com)
j=0
while [ "$j" -le 50 ]
do
        for i in ${URL[@]}
        do
                curl -I -k https://"$i"
        done
        j=$(expr "$j" + 1)
done
