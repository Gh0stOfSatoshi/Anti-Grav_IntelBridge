function generateAutoArgosDailyBrief() {
  const today = new Date();
  const docName = `AutoArgos Daily Brief - ${Utilities.formatDate(today, Session.getScriptTimeZone(), 'yyyy-MM-dd')}`;
  
  // 1. Create the new Google Doc
  let doc = DocumentApp.create(docName);
  let body = doc.getBody();
  
  body.insertParagraph(0, 'AutoArgos Daily Briefing').setHeading(DocumentApp.ParagraphHeading.HEADING1);
  body.appendParagraph(`Generated automatically at 6:00 AM on ${today.toDateString()}`);
  body.appendHorizontalRule();
  
  // 2. Fetch Calendar Events for Today
  body.appendParagraph('📅 Today\'s Meetings & Agenda').setHeading(DocumentApp.ParagraphHeading.HEADING2);
  const calendar = CalendarApp.getDefaultCalendar();
  const events = calendar.getEventsForDay(today);
  
  if (events.length === 0) {
    body.appendParagraph('No meetings scheduled for today.');
  } else {
    events.forEach(event => {
      let startTime = Utilities.formatDate(event.getStartTime(), Session.getScriptTimeZone(), 'hh:mm a');
      let endTime = Utilities.formatDate(event.getEndTime(), Session.getScriptTimeZone(), 'hh:mm a');
      let attendees = event.getGuestList().map(g => g.getEmail()).join(', ');
      
      body.appendParagraph(`• [${startTime} - ${endTime}] ${event.getTitle()}`);
      if (attendees) body.appendParagraph(`    Attendees: ${attendees}`).setItalic(true);
      if (event.getDescription()) body.appendParagraph(`    Context: ${event.getDescription().substring(0, 100)}...`);
    });
  }
  
  body.appendHorizontalRule();
  
  // 3. Fetch Priority Unread Gmail
  body.appendParagraph('✉️ High-Priority Unread Gmails').setHeading(DocumentApp.ParagraphHeading.HEADING2);
  // Search for unread emails from the last 24 hours
  const threads = GmailApp.search('is:unread newer_than:1d');
  
  let priorityCount = 0;
  for (let i = 0; i < Math.min(threads.length, 10); i++) {
    let thread = threads[i];
    let msg = thread.getMessages()[0];
    
    // Filter for emails that might be important (you can adjust this logic)
    if (msg.getFrom().includes('important') || thread.getMessageCount() > 1 || msg.isStarred()) {
      body.appendParagraph(`• From: ${msg.getFrom()}`);
      body.appendParagraph(`  Subject: ${msg.getSubject()}`);
      body.appendParagraph(`  Snippet: ${msg.getPlainBody().substring(0, 150)}...`).setItalic(true);
      body.appendParagraph('');
      priorityCount++;
    }
    
    if (priorityCount >= 5) break; // Limit to top 5
  }
  
  if (priorityCount === 0) {
    body.appendParagraph('No high-priority unread emails found.');
  }
  
  // Return the URL so it can be logged or accessed
  Logger.log('Brief generated: ' + doc.getUrl());
}
