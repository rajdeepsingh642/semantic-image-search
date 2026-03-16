# Semantic Image Search System - Complete Guide

## 🏗️ System Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Client App    │───▶│     n8n          │───▶│  OpenSearch     │
│  (Upload/Search)│    │   Workflows      │    │   Vector DB     │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                              │                         │
                              ▼                         ▼
                       ┌──────────────────┐    ┌─────────────────┐
                       │  CLIP Service    │    │   Image Files   │
                       │  (Port 8001)     │    │  (Uploads Dir)  │
                       └──────────────────┘    └─────────────────┘
```

## 📋 Workflows Overview

### 1. Indexing Workflow: Semantic Image Indexing
**Purpose**: Images ko CLIP embeddings ke saath OpenSearch mein store karta hai

#### Flow:
```
Webhook (Upload) → Process One by One → Get CLIP Embedding → Format for OpenSearch → Save to OpenSearch
```

#### Step-by-Step Explanation:

**Step 1: Webhook (Upload)**
- **Endpoint**: `POST /webhook/index-images`
- **Purpose**: Client se image receive karta hai
- **Input**: Multipart form data with image file

**Step 2: Process One by One**
- **Purpose**: Multiple images ko individually process karta hai
- **Batch Size**: 1 (ek image ek baar mein)

**Step 3: Get CLIP Embedding**
- **Purpose**: Image ko 512-dimension vector mein convert karta hai
- **Service**: `http://192.168.1.91:8001/embed`
- **Method**: POST with binary data
- **Binary Mapping**: `data:file` (n8n data ko server ke 'file' field mein bhejta hai)

**Step 4: Format for OpenSearch**
- **Purpose**: Data ko OpenSearch ke format mein shape karta hai
- **JavaScript Code**:
```javascript
const fileName = $('Process One by One').item.binary.data.fileName;
const embedding = $json.embedding;

return {
  image_id: fileName,
  image_url: `http://192.168.1.91/uploads/${fileName}`,
  created_at: $now.toISO(),
  embedding: embedding
};
```

**Step 5: Save to OpenSearch**
- **Purpose**: Formatted data ko OpenSearch mein store karta hai
- **Index**: `image_semantic`
- **Method**: POST to `/_doc` endpoint
- **Authentication**: Basic Auth (admin:DevOps#Rajdeep123)

---

### 2. Search Workflow: Semantic Image Search
**Purpose**: Query image ke similar images dhoondta hai using vector similarity

#### Flow:
```
Webhook (Search) → Get Query Embedding → OpenSearch KNN Search
```

#### Step-by-Step Explanation:

**Step 1: Webhook (Search)**
- **Endpoint**: `POST /webhook/search-similar`
- **Purpose**: Search query image receive karta hai
- **Input**: Multipart form data with query image

**Step 2: Get Query Embedding**
- **Purpose**: Query image ko bhi 512-dimension vector mein convert karta hai
- **Service**: `http://192.168.1.91:8001/embed`
- **Binary Mapping**: `data:file` (same as indexing)

**Step 3: OpenSearch KNN Search**
- **Purpose**: Vector similarity search perform karta hai
- **Query**: KNN (K-Nearest Neighbors) search
- **JSON Body**:
```json
={{
  "size": 12,
  "query": {
    "knn": {
      "embedding": {
        "vector": $json.embedding,
        "k": 12
      }
    }
  }
}}
```

## 🧠 Understanding Embeddings

### What is an Embedding?
An embedding is a numerical representation of data (images, text, audio) in a high-dimensional vector space where:

- **Similar items** are **closer** to each other
- **Different items** are **farther** apart
- **Dimensions capture semantic features**

### Technical Details:
- **Model**: CLIP ViT-B/32
- **Vector Size**: 512 dimensions
- **Data Type**: Float32 array
- **Normalization**: L2 normalized (unit vectors)

### Example Vector (simplified):
```
car1.jpg embedding: [0.123, -0.456, 0.789, 0.234, ..., 0.567] (512 numbers)
dog1.jpg embedding: [0.234, 0.567, -0.123, 0.890, ..., -0.345] (512 numbers)
```

### Semantic Meaning:
- **Cars**: Similar vectors for cars, buses, trucks
- **Animals**: Similar vectors for dogs, cats, wolves
- **Objects**: Different vectors from animals and vehicles

## 📡 HTTP API Examples

### 1. Index an Image
```bash
curl -X POST \
  -F "data=@test_images/car1.jpg" \
  http://192.168.1.98:5678/webhook/index-images
```

**Request Body**: Multipart form data
```
Content-Type: multipart/form-data
--boundary
Content-Disposition: form-data; name="data"; filename="car1.jpg"
Content-Type: image/jpeg
[binary image data]
--boundary--
```

### 2. Search Similar Images
```bash
curl -X POST \
  -F "data=@test_images/car1.jpg" \
  http://192.168.1.98:5678/webhook/search-similar
```

**Request Body**: Same multipart format as indexing

### 3. Direct CLIP Service (for testing)
```bash
curl -X POST \
  -F "file=@test_images/car1.jpg" \
  http://192.168.1.91:8001/embed
```

**Response**:
```json
{
  "dims": 512,
  "embedding": [0.123, -0.456, 0.789, ...] // 512 numbers
}
```

## 🗄️ OpenSearch Schema

### Index: `image_semantic`
```json
{
  "mappings": {
    "properties": {
      "image_id": {"type": "keyword"},
      "image_url": {"type": "keyword"},
      "created_at": {"type": "date"},
      "embedding": {
        "type": "knn_vector",
        "dimension": 512,
        "method": {
          "name": "hnsw",
          "space_type": "l2",
          "engine": "nmslib"
        }
      }
    }
  }
}
```

### Sample Document:
```json
{
  "image_id": "car1.jpg",
  "image_url": "http://192.168.1.91/uploads/car1.jpg",
  "created_at": "2026-03-16T13:17:45.690+05:30",
  "embedding": [0.123, -0.456, 0.789, ...] // 512 numbers
}
```

## 🔧 Configuration Details

### CLIP Service (FastAPI)
- **Port**: 8001
- **Endpoint**: `/embed`
- **Method**: POST
- **Input**: Multipart form with `file` field
- **Output**: JSON with embedding vector

### n8n Workflows
- **Indexing Webhook**: `/webhook/index-images`
- **Search Webhook**: `/webhook/search-similar`
- **OpenSearch URL**: `https://192.168.1.98:9200`
- **Authentication**: Basic Auth

### OpenSearch
- **Host**: 192.168.1.98
- **Port**: 9200
- **Index**: `image_semantic`
- **SSL**: Self-signed (ignore SSL issues)

## 📊 Search Results Format

```json
{
  "took": 15,
  "timed_out": false,
  "_shards": {"total": 1, "successful": 1, "skipped": 0, "failed": 0},
  "hits": {
    "total": {"value": 11, "relation": "eq"},
    "max_score": 0.99999976,
    "hits": [
      {
        "_index": "image_semantic",
        "_id": "GNyd9ZwB8H5Csdkaf-fJ",
        "_score": 0.99999976,
        "_source": {
          "image_id": "car1.jpg",
          "image_url": "http://192.168.1.91/uploads/car1.jpg",
          "created_at": "2026-03-16T13:17:45.690+05:30",
          "embedding": [0.123, -0.456, 0.789, ...]
        }
      }
    ]
  }
}
```

## 🚀 Bulk Import Example

### Script for Multiple Images:
```bash
#!/bin/bash
for file in test_images/*.jpg; do
  echo "Processing: $file"
  curl -X POST -F "data=@$file" \
    http://192.168.1.98:5678/webhook/index-images
  sleep 0.5
done
```

### Check Index Count:
```bash
curl -k -u admin:DevOps#Rajdeep123 \
  https://192.168.1.98:9200/image_semantic/_count
```

## 🔍 Troubleshooting

### Common Issues:
1. **"Field required" error**: Check binary property mapping (`data:file`)
2. **SSL errors**: Enable "Ignore SSL Issues" in HTTP nodes
3. **Authentication errors**: Verify OpenSearch credentials
4. **No results**: Check if images are indexed properly

### Debug Commands:
```bash
# Check CLIP service
curl http://192.168.1.91:8001/health

# Check OpenSearch cluster
curl -k -u admin:DevOps#Rajdeep123 \
  https://192.168.1.98:9200/_cluster/health

# Check index documents
curl -k -u admin:DevOps#Rajdeep123 \
  https://192.168.1.98:9200/image_semantic/_search?size=0
```

## 📈 Performance Metrics

### Embedding Generation:
- **Time**: ~200-500ms per image
- **Memory**: ~2GB for CLIP model
- **GPU**: Optional (falls back to CPU)

### Search Performance:
- **Indexing Time**: Linear with number of images
- **Search Time**: ~10-50ms for 1000 images
- **Accuracy**: High for semantic similarity

## 🎯 Use Cases

1. **E-commerce**: Similar product recommendations
2. **Social Media**: Content-based image discovery
3. **Security**: Duplicate image detection
4. **Medical**: Similar medical image search
5. **Education**: Visual learning material search

---

*Generated on: 2026-03-16*
*System Status: ✅ Fully Operational*
