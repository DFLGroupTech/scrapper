
import { serve } from "https://deno.land/std@0.168.0/http/server.ts"
import { createClient } from "https://esm.sh/@supabase/supabase-js@2"

const APIFY_API_TOKEN = Deno.env.get('APIFY_API_TOKEN')
const SUPABASE_URL = Deno.env.get('SUPABASE_URL')
const SUPABASE_SERVICE_ROLE_KEY = Deno.env.get('SUPABASE_SERVICE_ROLE_KEY')

serve(async (req) => {
    try {
        // 1. Validate Secret (Optional but recommended)
        // const url = new URL(req.url)
        // if (url.searchParams.get('secret') !== 'MY_SECRET') {
        //   return new Response("Unauthorized", { status: 401 })
        // }

        // 2. Parse Webhook Body
        const body = await req.json()
        console.log("Received Webhook:", JSON.stringify(body))

        // Apify usually sends: { eventType: 'ACTOR.RUN.SUCCEEDED', resource: { defaultDatasetId: '...' } }
        const datasetId = body.resource?.defaultDatasetId

        if (!datasetId) {
            return new Response(JSON.stringify({ message: "No datasetId found" }), {
                headers: { "Content-Type": "application/json" },
                status: 400,
            })
        }

        // 3. Fetch Data from Apify
        console.log(`Fetching dataset: ${datasetId}`)
        const apifyUrl = `https://api.apify.com/v2/datasets/${datasetId}/items?token=${APIFY_API_TOKEN}`
        const datasetRes = await fetch(apifyUrl)

        if (!datasetRes.ok) {
            throw new Error(`Failed to fetch dataset: ${datasetRes.statusText}`)
        }

        const items = await datasetRes.json()
        console.log(`Fetched ${items.length} items`)

        // 4. Initialize Supabase
        const supabase = createClient(SUPABASE_URL!, SUPABASE_SERVICE_ROLE_KEY!)

        // 5. Process and Insert Items
        const results = []

        for (const item of items) {
            // Normalize Item
            // Assumes LinkedIn or YouTube scraper format
            const content = item.text || item.description || item.caption || ""
            const url = item.url || item.postUrl || item.videoUrl
            const publishedAt = item.date || item.publishedAt || new Date().toISOString()
            const title = item.title || item.videoTitle || "Social Post"

            // We need a leader_id. 
            // Strategy: Try to find leader by matching name in DB with author name in item, OR pass leader_id in webhook query?
            // For now, let's try to match by name if present.
            let leaderId = null
            const authorName = item.authorName || item.channelName || item.p_author_name

            if (authorName) {
                const { data: leaders } = await supabase
                    .table('leaders')
                    .select('id')
                    .ilike('name', `%${authorName}%`)
                    .limit(1)

                if (leaders && leaders.length > 0) {
                    leaderId = leaders[0].id
                }
            }

            // Fallback: if we can't find leader, we might skip or insert with null (if allowed)
            // Schema says content_items.leader_id is nullable? Let's check schema. 
            // Actually schema usually requires it.

            if (!leaderId) {
                console.log(`Skipping item ${url} - matchable leader not found for author ${authorName}`)
                continue
            }

            const contentData = {
                leader_id: leaderId,
                source_type: 'linkedin', // defaulting, or detect from url
                title: title,
                url: url,
                full_text: content,
                published_at: publishedAt,
                external_id: url // Deduplication key
            }

            // Upsert Content
            const { data: inserted, error } = await supabase
                .table('content_items')
                .upsert(contentData, { onConflict: 'leader_id, external_id' })
                .select()

            if (error) {
                console.error("Error inserting:", error)
            } else {
                results.push(inserted[0])

                // Create Insight (Simple Pass-through)
                const insightData = {
                    content_item_id: inserted[0].id,
                    quote: content.substring(0, 200), // simplistic
                    topic: "New Post",
                    sentiment: "Neutral",
                    context: "Webhook Ingestion"
                }
                await supabase.table('insights').insert(insightData)
            }
        }

        return new Response(JSON.stringify({ message: "Success", processed: results.length }), {
            headers: { "Content-Type": "application/json" },
            status: 200,
        })

    } catch (error) {
        console.error(error)
        return new Response(JSON.stringify({ error: error.message }), {
            headers: { "Content-Type": "application/json" },
            status: 500,
        })
    }
})
