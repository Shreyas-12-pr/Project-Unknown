export const contact = "pilot@example.invalid"; // Local fixture only. Preserve the hosted recipient on deployment.
export const topics = ["Pilot assessment", "Product support", "Data handling"];
export const aims = ["Review a proposed cut", "Prepare for a renewal", "Understand the replay", "Discuss another need"];
export function draft(topic:string, goal:string, count:string) {
  const request = topic==="Pilot assessment"?"Can we arrange a walkthrough with synthetic data?":topic==="Product support"?"How can I get help with this workflow?":"Can you explain your data handling and deletion process?";
  const body = ["Hello SignalTrial,", "", "I'd like to discuss SignalTrial.",
    "Topic: "+topic, "Goal: "+goal, "Prepared incident count: "+count,
    "", request, "",
    "Please keep this first discussion free of logs, incident identifiers, secrets and attachments."].join("\r\n");
  return {body,href:"mailto:"+contact+"?subject="+encodeURIComponent("SignalTrial | "+topic)+"&body="+encodeURIComponent(body)};
}
