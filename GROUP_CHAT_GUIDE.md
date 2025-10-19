# 👥 WhatsApp Group Chat Guide

## How to Use the Bot in WhatsApp Groups

Your bot is now **group-ready**! It will automatically work in group chats.

---

## 🚀 Quick Setup for Groups

### Step 1: Add the Twilio Number to a Group

1. **Create a new WhatsApp group** or use an existing one
2. **Add the Twilio number** as a participant: **+14155238886**
3. That's it! The bot is now in your group

### Step 2: Test the Bot in the Group

Send this message in the group:
```
/summarizer help
```

The bot will respond with help information!

---

## 💬 How It Works in Groups

### ✅ What the Bot Does:

1. **Receives ALL group messages** - Every message sent in the group is stored
2. **Responds to commands** - Anyone can trigger the bot with `/summarizer`
3. **Summarizes group chat** - Creates summaries of group conversations
4. **Sends to the group** - Summary is posted back to the group

### 📊 Group Message Storage:

- Messages are stored with the **group ID** (not individual user numbers)
- When you request a summary, you get **all group messages** from that time period
- The summary includes conversations from **all group members**

---

## 🎯 Using the Bot in Groups

### Commands (Anyone in the Group Can Use):

```bash
# Get help
/summarizer help

# Get 1-hour summary of group chat
/summarizer 1hr

# Get 3-hour summary of group chat
/summarizer 3hr

# Get 6-hour summary of group chat
/summarizer 6hr

# Get 24-hour summary of group chat
/summarizer 24hr
```

### Example Group Usage:

```
User1: Hey everyone, what time is the meeting tomorrow?
User2: I think it's at 3 PM
User1: Can someone confirm?
User3: Yes, 3 PM in conference room B
User1: Thanks!

[Later in the day]
User4: /summarizer 6hr

Bot: 📊 Summary of last 6 hour(s)

Meeting Schedule Discussion:
• Meeting confirmed for tomorrow at 3 PM
• Location: Conference Room B
• Participants discussed and confirmed timing
```

---

## 🔄 Daily Summaries for Groups

### Enable Daily Summaries for a Group:

1. **Send a message in the group** (so the bot receives it)
2. **Check the bot logs** to find the group ID:
   ```bash
   docker-compose logs | grep "Received message from"
   ```
   
   You'll see something like:
   ```
   Received message from whatsapp:+1234567890@g.us: Hello
   ```
   
   The group ID is: `whatsapp:+1234567890@g.us`

3. **Add the group ID to `.env`**:
   ```bash
   nano .env
   ```
   
   Update `TARGET_NUMBERS` to include the group ID:
   ```
   TARGET_NUMBERS=whatsapp:+919650670652,whatsapp:+1234567890@g.us
   ```

4. **Restart the bot**:
   ```bash
   docker-compose restart
   ```

Now the group will receive **automatic daily summaries at 23:59**!

---

## 🎨 Group-Specific Features

### Group Message Summaries Include:

✅ **All participants** - Messages from everyone in the group
✅ **Conversation threads** - Related discussions grouped together
✅ **Key decisions** - Important points highlighted
✅ **Action items** - Tasks mentioned in the conversation
✅ **Questions & Answers** - Q&A pairs identified

### Example Group Summary:

```
📊 Summary of last 24 hour(s)

Key Discussions:
• Project deadline moved to Friday
• Budget approved: $10,000
• Team lead assigned: Sarah

Action Items:
• John to prepare presentation by Wednesday
• Maria to review contracts
• Everyone to attend Thursday 2 PM meeting

Decisions Made:
• New design approved
• Marketing campaign starts Monday
• Hiring freeze lifted

Questions Raised:
• Q: Who handles client communication?
  A: Sarah will be the main contact
```

---

## 📱 Multiple Groups Support

You can add the bot to **multiple groups**!

### Each Group Works Independently:

- ✅ Each group has its **own message history**
- ✅ Summaries are **group-specific** (only that group's messages)
- ✅ Commands work **per group** (summary shows only that group's chat)
- ✅ Daily summaries can be **enabled per group**

### Example with Multiple Groups:

```env
# .env file
TARGET_NUMBERS=whatsapp:+919650670652,whatsapp:+1111111111@g.us,whatsapp:+2222222222@g.us
```

This will send daily summaries to:
- Your personal number
- Group 1
- Group 2

---

## 🔍 How to Identify Group IDs

### Method 1: Check Logs

1. Send a message in the group
2. Check bot logs:
   ```bash
   docker-compose logs | grep "Received message from"
   ```

3. Look for the group ID format:
   ```
   Received message from whatsapp:+1234567890@g.us: message text
   ```

### Method 2: Use the Database

1. Access the database:
   ```bash
   docker exec -it whatsapp-summarizer-bot python -c "
   from database import Database
   db = Database()
   session = db.get_session()
   from sqlalchemy import distinct
   groups = session.query(distinct(db.Message.__table__.c.from_number)).filter(
       db.Message.__table__.c.from_number.like('%@g.us%')
   ).all()
   print('Groups:')
   for g in groups:
       print(g[0])
   "
   ```

---

## ⚙️ Group Chat Configuration

### Current Configuration:

The bot is **already configured** to work with groups! No additional setup needed.

### How Groups are Detected:

- **Individual chat**: `whatsapp:+1234567890`
- **Group chat**: `whatsapp:+1234567890@g.us` (has `@g.us`)

The bot automatically handles both!

---

## 🧪 Testing in Groups

### Test Flow:

1. **Add bot to group**: Add +14155238886 to any WhatsApp group

2. **Send test messages**:
   ```
   User1: Planning the party for next week
   User2: Saturday works for me
   User3: I'll bring snacks
   ```

3. **Request summary**:
   ```
   /summarizer 1hr
   ```

4. **Bot responds**:
   ```
   📊 Summary of last 1 hour(s)
   
   Party Planning:
   • Event scheduled for next Saturday
   • User3 volunteered to bring snacks
   • Group discussing party arrangements
   ```

---

## 📋 Best Practices for Groups

### ✅ DO:

- Use the bot for **meeting summaries**
- Request summaries **after discussions** to capture decisions
- Enable **daily summaries** for active groups
- Use specific time ranges (e.g., `/summarizer 2hr` after a 2-hour discussion)

### ❌ DON'T:

- Request very long summaries (>24hr) for busy groups (too much data)
- Spam commands - use wisely
- Expect summaries of messages before the bot was added

---

## 🎯 Common Group Use Cases

### 1. Team Meetings
```
After meeting: /summarizer 2hr
→ Get summary of meeting discussion
```

### 2. Project Planning
```
End of day: /summarizer 24hr
→ See all decisions and action items
```

### 3. Family/Friends Groups
```
Weekend recap: /summarizer 72hr
→ Catch up on weekend conversations
```

### 4. Study Groups
```
After study session: /summarizer 3hr
→ Review topics discussed
```

---

## 🔧 Troubleshooting Groups

### Bot not responding in group?

1. **Check if bot received the message**:
   ```bash
   docker-compose logs -f
   ```

2. **Verify command format**:
   - Must start with `/summarizer`
   - Correct: `/summarizer 1hr`
   - Wrong: `summarizer 1hr` (missing /)

3. **Check webhook is working**:
   ```bash
   curl http://localhost:5001/health
   ```

### "No messages found"?

- This is normal if group just created
- Send some messages first
- Then request summary

### Summary only shows my messages?

- This shouldn't happen - bot stores ALL group messages
- Check logs to verify all messages are being received
- Try requesting a longer time period

---

## 📊 Group Statistics

### What Gets Summarized:

✅ All text messages
✅ Messages from all group members  
✅ Questions and answers
✅ Links shared (mentioned in summary)
✅ Decisions and action items

### Not Included (Currently):

❌ Images/Videos (only text is summarized)
❌ Voice messages (not supported yet)
❌ Deleted messages
❌ Messages sent before bot was added

---

## 🚀 Next Steps

1. ✅ **Add bot to your group** - Add +14155238886
2. ✅ **Test with `/summarizer help`**
3. 💬 **Send some messages** in the group
4. 📊 **Request summary** with `/summarizer 1hr`
5. ⭐ **Enable daily summaries** (optional - add group ID to `.env`)

---

## 💡 Pro Tips

1. **Best Time Ranges**:
   - Short meetings: `/summarizer 1hr` or `/summarizer 2hr`
   - Full day recap: `/summarizer 24hr`
   - Weekly recap: `/summarizer 168hr` (max)

2. **Group Naming**:
   - Summaries work better with focused discussions
   - For multi-topic groups, use shorter time ranges

3. **Scheduling**:
   - Set daily summary time to match your timezone
   - Default is 23:59 UTC

---

## ✅ You're All Set!

Your bot now works in:
- ✅ **Individual chats**
- ✅ **Group chats**
- ✅ **Multiple groups simultaneously**

Just add the Twilio number (+14155238886) to any group and start using `/summarizer` commands!

---

**Happy summarizing!** 🤖👥
